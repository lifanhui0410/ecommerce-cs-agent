import json
from pathlib import Path


LABELS = [
    "logistics_query",
    "order_query",
    "return_refund",
    "exchange_after_sale",
    "invoice_query",
    "product_consult",
    "human_transfer",
]


INPUT_PATH = Path("data/sft/intent_test.jsonl")
OUTPUT_PATH = Path("data/mlx_intent/test.jsonl")


def make_instruction_sample(text: str, label: str):
    labels = "、".join(LABELS)

    user_content = (
        "请判断下面用户消息属于哪一类电商客服意图。\n"
        f"候选标签：{labels}\n"
        "只输出一个标签，不要解释。\n\n"
        f"用户消息：{text}"
    )

    return {
        "messages": [
            {
                "role": "system",
                "content": "你是电商客服意图分类器，只能输出给定候选标签中的一个。"
            },
            {
                "role": "user",
                "content": user_content
            },
            {
                "role": "assistant",
                "content": label
            }
        ]
    }


def main():
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    count = 0

    with INPUT_PATH.open("r", encoding="utf-8") as fin, OUTPUT_PATH.open("w", encoding="utf-8") as fout:
        for line in fin:
            row = json.loads(line)
            sample = make_instruction_sample(row["text"], row["label"])
            fout.write(json.dumps(sample, ensure_ascii=False) + "\n")
            count += 1

    print(f"Saved: {OUTPUT_PATH}")
    print(f"Count: {count}")


if __name__ == "__main__":
    main()
