import sys
import json
import argparse
from pathlib import Path
from typing import Dict, Any, List


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))


DEFAULT_EVAL_PATH = Path("data/eval/intent_eval.jsonl")
DEFAULT_REPORT_JSON_PATH = Path("storage/eval/intent_eval_report.json")
DEFAULT_REPORT_MD_PATH = Path("storage/eval/intent_eval_report.md")


INTENTS = [
    "logistics_query",
    "order_query",
    "return_refund",
    "exchange_after_sale",
    "invoice_query",
    "product_consult",
    "human_transfer",
]


def load_jsonl(path: Path) -> List[Dict[str, Any]]:
    rows = []

    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()

            if not line:
                continue

            rows.append(json.loads(line))

    return rows


def classify_intent(text: str) -> str:
    """
    规则版意图分类器 v2。
    优化点：
    1. 先识别转人工、发票、换货等高确定性意图。
    2. 物流查询优先于订单查询，避免“订单ODxxx的物流到哪了”被误判为 order_query。
    3. 商品品类相关的“能退吗/七天无理由”归为 product_consult，避免和 return_refund 混淆。
    4. 补充“我不想和机器人说了”等转人工表达。
    """

    t = text.lower()
    t = (
        t
        .replace(" ", "")
        .replace("　", "")
        .replace("，", "")
        .replace(",", "")
        .replace("？", "")
        .replace("?", "")
    )

    def has_any(keywords):
        return any(k in t for k in keywords)

    human_keywords = [
        "人工", "真人", "真人客服", "人工客服", "接人工",
        "转人工", "投诉", "解决不了", "不想和机器人", "机器人说",
        "真人联系", "人工处理"
    ]

    invoice_keywords = [
        "发票", "税号", "抬头", "电子发票", "开票",
        "企业发票", "个人发票", "发票邮箱"
    ]

    exchange_keywords = [
        "换货", "换一个", "换成", "大一号", "小一号",
        "颜色发错", "尺码不合适", "规格不对", "型号不对",
        "不是我买的颜色"
    ]

    product_specific_keywords = [
        "家居用品", "美妆个护", "数码配件", "耳机",
        "商品保修", "保修范围", "主要卖哪些商品",
        "有什么规格", "还有库存", "商品页面", "什么颜色"
    ]

    product_return_like_keywords = [
        "能退吗", "可以退吗", "支持七天无理由", "七天无理由吗"
    ]

    logistics_keywords = [
        "物流", "快递", "包裹", "货物", "派送", "运输",
        "发货", "送到", "到哪", "没更新", "进度"
    ]

    order_keywords = [
        "查订单", "查询订单", "订单状态", "订单信息", "订单详情",
        "订单号", "付款成功", "处理到哪一步", "刚才下的订单",
        "确认一下订单", "看一下订单"
    ]

    return_keywords = [
        "退货", "退款", "退掉", "不想要", "七天无理由",
        "破损了我要退", "申请退款", "办理退货", "能退吗",
        "退货运费", "多久能退款"
    ]

    product_keywords = [
        "商品", "库存", "规格", "保修", "型号", "数码配件",
        "主要卖", "颜色", "家居用品", "美妆", "保修范围",
        "适合什么场景"
    ]

    # 1. 高确定性意图优先
    if has_any(human_keywords):
        return "human_transfer"

    if has_any(invoice_keywords):
        return "invoice_query"

    if has_any(exchange_keywords):
        return "exchange_after_sale"

    # 2. 商品品类咨询中的售后可退问题，归为商品咨询
    if has_any(product_specific_keywords) and has_any(product_return_like_keywords):
        return "product_consult"

    # 3. 显式物流表达优先：即使句子里有订单号，只要问的是快递/物流/包裹到哪，本质仍是物流查询
    explicit_logistics_subjects = ["物流", "快递", "包裹", "货物"]
    explicit_logistics_actions = ["到哪", "进度", "没更新", "送到", "派送", "运输", "发货"]

    if has_any(explicit_logistics_subjects) and has_any(explicit_logistics_actions):
        return "logistics_query"

    # 4. 明确订单详情/订单状态/订单付款类，优先归为订单查询
    # 特别处理“订单现在处理到哪一步了”，避免被“到哪”误判为物流。
    if has_any(order_keywords):
        return "order_query"

    if "订单" in t and has_any(["状态", "信息", "详情", "处理", "付款", "查询", "确认", "看一下", "处理到哪一步"]):
        return "order_query"

    # 4. 物流查询：物流/快递/包裹/货物到哪，本质是物流查询
    if has_any(logistics_keywords):
        return "logistics_query"

    if "订单" in t and has_any(["状态", "信息", "详情", "处理", "付款", "查询", "确认", "看一下"]):
        return "order_query"

    # 5. 退货退款
    if has_any(return_keywords):
        return "return_refund"

    # 6. 商品咨询
    if has_any(product_keywords):
        return "product_consult"

    if "订单" in t:
        return "order_query"

    return "product_consult"



def safe_div(a: float, b: float) -> float:
    if b == 0:
        return 0.0
    return a / b


def evaluate(rows: List[Dict[str, Any]]) -> Dict[str, Any]:
    details = []

    confusion = {
        label: {pred: 0 for pred in INTENTS}
        for label in INTENTS
    }

    total = 0
    correct = 0

    for row in rows:
        text = row["text"]
        label = row["label"]
        pred = classify_intent(text)

        is_correct = pred == label

        total += 1
        correct += int(is_correct)

        if label in confusion and pred in confusion[label]:
            confusion[label][pred] += 1

        details.append({
            "id": row["id"],
            "text": text,
            "label": label,
            "pred": pred,
            "correct": is_correct
        })

    per_class = {}

    for intent in INTENTS:
        tp = confusion[intent][intent]
        fp = sum(confusion[label][intent] for label in INTENTS if label != intent)
        fn = sum(confusion[intent][pred] for pred in INTENTS if pred != intent)

        precision = safe_div(tp, tp + fp)
        recall = safe_div(tp, tp + fn)
        f1 = safe_div(2 * precision * recall, precision + recall)

        per_class[intent] = {
            "precision": round(precision, 4),
            "recall": round(recall, 4),
            "f1": round(f1, 4),
            "support": sum(confusion[intent].values())
        }

    macro_f1 = safe_div(
        sum(item["f1"] for item in per_class.values()),
        len(per_class)
    )

    summary = {
        "total": total,
        "correct": correct,
        "accuracy": round(safe_div(correct, total), 4),
        "macro_f1": round(macro_f1, 4),
    }

    return {
        "summary": summary,
        "per_class": per_class,
        "confusion_matrix": confusion,
        "details": details,
    }


def write_reports(report: Dict[str, Any], json_path: Path, md_path: Path):
    json_path.parent.mkdir(parents=True, exist_ok=True)

    json_path.write_text(
        json.dumps(report, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

    summary = report["summary"]
    per_class = report["per_class"]
    details = report["details"]

    md_lines = []
    md_lines.append("# 7 类意图分类评测报告\n")
    md_lines.append("## Summary\n")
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

    errors = [item for item in details if not item["correct"]]

    if not errors:
        md_lines.append("No error cases.")
    else:
        for item in errors:
            md_lines.append(
                f"- {item['id']} text={item['text']} label={item['label']} pred={item['pred']}"
            )

    md_path.write_text(
        "\n".join(md_lines),
        encoding="utf-8"
    )


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--input",
        type=str,
        default=str(DEFAULT_EVAL_PATH),
        help="输入 jsonl 评测集路径"
    )
    parser.add_argument(
        "--output-json",
        type=str,
        default=str(DEFAULT_REPORT_JSON_PATH),
        help="输出 JSON 报告路径"
    )
    parser.add_argument(
        "--output-md",
        type=str,
        default=str(DEFAULT_REPORT_MD_PATH),
        help="输出 Markdown 报告路径"
    )
    return parser.parse_args()


def main():
    args = parse_args()

    eval_path = Path(args.input)
    json_path = Path(args.output_json)
    md_path = Path(args.output_md)

    rows = load_jsonl(eval_path)
    report = evaluate(rows)

    write_reports(report, json_path, md_path)

    print("Intent eval finished.")
    print(f"Input: {eval_path}")
    print(json.dumps(report["summary"], ensure_ascii=False, indent=2))
    print(f"JSON report: {json_path}")
    print(f"Markdown report: {md_path}")


if __name__ == "__main__":
    main()
