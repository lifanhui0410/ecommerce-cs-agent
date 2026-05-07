import argparse
import json
import sys
from pathlib import Path
from typing import Dict, Any, List


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))


try:
    from mlx_lm import load, generate
except Exception:
    from mlx_lm.utils import load
    from mlx_lm.generate import generate


LABELS = [
    "logistics_query",
    "order_query",
    "return_refund",
    "exchange_after_sale",
    "invoice_query",
    "product_consult",
    "human_transfer",
]


SYSTEM_PROMPT = "你是电商客服意图分类器，只能输出给定候选标签中的一个。"


def build_user_prompt(text: str) -> str:
    labels = "、".join(LABELS)

    return (
        "请判断下面用户消息属于哪一类电商客服意图。\n"
        f"候选标签：{labels}\n"
        "只输出一个标签，不要解释。\n\n"
        f"用户消息：{text}"
    )


def build_prompt(tokenizer, text: str) -> str:
    messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT,
        },
        {
            "role": "user",
            "content": build_user_prompt(text),
        },
    ]

    # 尽量使用模型自己的 chat template，和训练 messages 格式对齐
    try:
        return tokenizer.apply_chat_template(
            messages,
            tokenize=False,
            add_generation_prompt=True,
        )
    except Exception:
        return (
            f"{SYSTEM_PROMPT}\n\n"
            f"{build_user_prompt(text)}\n\n"
            "答案："
        )


def load_jsonl(path: Path) -> List[Dict[str, Any]]:
    rows = []

    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()

            if not line:
                continue

            rows.append(json.loads(line))

    return rows


def crop_generated_part(raw_output: str) -> str:
    """
    防止 mlx_lm.generate 返回 prompt + answer。
    如果输出里混入 prompt，就尽量只保留 assistant 后面的生成部分。
    """

    text = str(raw_output).strip()

    markers = [
        "<|im_start|>assistant",
        "assistant\n",
        "assistant:",
        "答案：",
        "答案:",
    ]

    for marker in markers:
        if marker in text:
            text = text.split(marker)[-1].strip()

    # 如果仍然包含“用户消息：”，说明可能是 prompt + generation，
    # 截断到最后一个用户消息之后，避免候选标签列表干扰预测。
    if "用户消息：" in text:
        text = text.split("用户消息：")[-1].strip()

    return text


def normalize_prediction(raw_output: str) -> str:
    text = crop_generated_part(raw_output)

    text = (
        text
        .replace("`", "")
        .replace("\n", " ")
        .replace("\t", " ")
        .strip()
    )

    # 优先取生成文本中最后出现的合法标签。
    # 这样即使前面残留了候选标签列表，也不会被第一个 logistics_query 误导。
    label_positions = []

    for label in LABELS:
        pos = text.rfind(label)

        if pos >= 0:
            label_positions.append((pos, label))

    if label_positions:
        label_positions.sort(reverse=True)
        return label_positions[0][1]

    # 中文兜底
    chinese_map = [
        ("物流", "logistics_query"),
        ("快递", "logistics_query"),
        ("包裹", "logistics_query"),
        ("订单", "order_query"),
        ("退货", "return_refund"),
        ("退款", "return_refund"),
        ("换货", "exchange_after_sale"),
        ("发票", "invoice_query"),
        ("商品", "product_consult"),
        ("库存", "product_consult"),
        ("保修", "product_consult"),
        ("人工", "human_transfer"),
        ("真人", "human_transfer"),
    ]

    for key, label in chinese_map:
        if key in text:
            return label

    return "__invalid__"


def safe_div(a: float, b: float) -> float:
    if b == 0:
        return 0.0
    return a / b


def call_generate(model, tokenizer, prompt: str, max_tokens: int) -> str:
    try:
        return generate(
            model,
            tokenizer,
            prompt=prompt,
            max_tokens=max_tokens,
            verbose=False,
        )
    except TypeError:
        return generate(
            model,
            tokenizer,
            prompt,
            max_tokens=max_tokens,
        )


def evaluate(
    model_name: str,
    adapter_path: str,
    input_path: Path,
    output_json: Path,
    output_md: Path,
    max_tokens: int,
    limit: int | None,
    debug: bool,
):
    print(f"Loading model: {model_name}")
    print(f"Adapter path: {adapter_path}")

    model, tokenizer = load(
        model_name,
        adapter_path=adapter_path,
    )

    rows = load_jsonl(input_path)

    if limit:
        rows = rows[:limit]

    confusion = {
        label: {pred: 0 for pred in LABELS + ["__invalid__"]}
        for label in LABELS
    }

    details = []
    total = 0
    correct = 0

    for idx, row in enumerate(rows, start=1):
        text = row["text"]
        label = row["label"]

        prompt = build_prompt(tokenizer, text)

        raw_output = call_generate(
            model=model,
            tokenizer=tokenizer,
            prompt=prompt,
            max_tokens=max_tokens,
        )

        pred = normalize_prediction(raw_output)
        is_correct = pred == label

        total += 1
        correct += int(is_correct)

        if label in confusion:
            if pred not in confusion[label]:
                confusion[label][pred] = 0
            confusion[label][pred] += 1

        detail = {
            "id": row.get("id", f"row_{idx}"),
            "text": text,
            "label": label,
            "pred": pred,
            "raw_output": str(raw_output).strip(),
            "cropped_output": crop_generated_part(str(raw_output)),
            "correct": is_correct,
        }

        details.append(detail)

        if debug and idx <= 5:
            print("=" * 80)
            print("TEXT:", text)
            print("LABEL:", label)
            print("PRED:", pred)
            print("RAW:", repr(str(raw_output)[:1000]))
            print("CROPPED:", repr(detail["cropped_output"][:500]))
            print("=" * 80)

        if idx % 20 == 0 or idx == len(rows):
            print(f"Evaluated {idx}/{len(rows)} | current_acc={correct / total:.4f}")

    per_class = {}

    for intent in LABELS:
        tp = confusion[intent].get(intent, 0)

        fp = sum(
            confusion[label].get(intent, 0)
            for label in LABELS
            if label != intent
        )

        fn = sum(
            count
            for pred, count in confusion[intent].items()
            if pred != intent
        )

        precision = safe_div(tp, tp + fp)
        recall = safe_div(tp, tp + fn)
        f1 = safe_div(2 * precision * recall, precision + recall)

        per_class[intent] = {
            "precision": round(precision, 4),
            "recall": round(recall, 4),
            "f1": round(f1, 4),
            "support": sum(confusion[intent].values()),
        }

    macro_f1 = safe_div(
        sum(item["f1"] for item in per_class.values()),
        len(per_class),
    )

    summary = {
        "model": model_name,
        "adapter_path": adapter_path,
        "input": str(input_path),
        "total": total,
        "correct": correct,
        "accuracy": round(safe_div(correct, total), 4),
        "macro_f1": round(macro_f1, 4),
    }

    report = {
        "summary": summary,
        "per_class": per_class,
        "confusion_matrix": confusion,
        "details": details,
    }

    output_json.parent.mkdir(parents=True, exist_ok=True)

    output_json.write_text(
        json.dumps(report, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    errors = [item for item in details if not item["correct"]]

    md_lines = []
    md_lines.append("# Qwen2.5 LoRA 意图分类评测报告\n")
    md_lines.append("## Summary\n")
    md_lines.append(f"- Model: {summary['model']}")
    md_lines.append(f"- Adapter: {summary['adapter_path']}")
    md_lines.append(f"- Input: {summary['input']}")
    md_lines.append(f"- Total: {summary['total']}")
    md_lines.append(f"- Correct: {summary['correct']}")
    md_lines.append(f"- Accuracy: {summary['accuracy']}")
    md_lines.append(f"- Macro-F1: {summary['macro_f1']}")

    md_lines.append("\n## Per-class Metrics\n")
    md_lines.append("| Intent | Precision | Recall | F1 | Support |")
    md_lines.append("|---|---:|---:|---:|---:|")

    for intent, metrics in per_class.items():
        md_lines.append(
            f"| {intent} | {metrics['precision']} | {metrics['recall']} | {metrics['f1']} | {metrics['support']} |"
        )

    md_lines.append("\n## Error Cases\n")

    if not errors:
        md_lines.append("No error cases.")
    else:
        for item in errors[:100]:
            md_lines.append(
                f"- {item['id']} text={item['text']} label={item['label']} pred={item['pred']} raw={item['raw_output']} cropped={item['cropped_output']}"
            )

    output_md.write_text(
        "\n".join(md_lines),
        encoding="utf-8",
    )

    print("MLX LoRA intent eval finished.")
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    print(f"JSON report: {output_json}")
    print(f"Markdown report: {output_md}")


def parse_args():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--model",
        type=str,
        default="Qwen/Qwen2.5-0.5B-Instruct",
    )

    parser.add_argument(
        "--adapter-path",
        type=str,
        default="adapters/qwen25_05b_intent_lora",
    )

    parser.add_argument(
        "--input",
        type=str,
        default="data/sft/intent_test.jsonl",
    )

    parser.add_argument(
        "--output-json",
        type=str,
        default="storage/eval/qwen25_05b_lora_intent_report.json",
    )

    parser.add_argument(
        "--output-md",
        type=str,
        default="storage/eval/qwen25_05b_lora_intent_report.md",
    )

    parser.add_argument(
        "--max-tokens",
        type=int,
        default=10,
    )

    parser.add_argument(
        "--limit",
        type=int,
        default=None,
    )

    parser.add_argument(
        "--debug",
        action="store_true",
    )

    return parser.parse_args()


def main():
    args = parse_args()

    evaluate(
        model_name=args.model,
        adapter_path=args.adapter_path,
        input_path=Path(args.input),
        output_json=Path(args.output_json),
        output_md=Path(args.output_md),
        max_tokens=args.max_tokens,
        limit=args.limit,
        debug=args.debug,
    )


if __name__ == "__main__":
    main()
