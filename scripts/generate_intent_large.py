import json
import random
from pathlib import Path
from collections import Counter


OUTPUT_PATH = Path("data/eval/intent_eval_large.jsonl")
random.seed(42)


INTENT_CONFIG = {
    "logistics_query": {
        "templates": [
            "我的{parcel}到哪里了",
            "帮我查一下{parcel}进度",
            "{parcel}现在是什么状态",
            "订单{order_id}的{parcel}到哪了",
            "{parcel}怎么还没更新",
            "我的包裹多久能送到",
            "快递是不是已经发货了",
            "为什么物流一直停在运输中",
            "快递显示派送中多久能到",
            "物流超过{days}天没更新怎么办",
        ],
        "slots": {
            "parcel": ["快递", "物流", "包裹", "货物"],
            "order_id": ["OD20250001", "OD20250002", "OD20251234"],
            "days": ["3", "5", "7"],
        }
    },
    "order_query": {
        "templates": [
            "帮我查一下订单{order_id}",
            "订单{order_id}是什么状态",
            "我想确认一下订单信息",
            "帮我看看这个订单有没有付款成功",
            "订单{order_id}手机号{phone}",
            "查询订单{order_id}，手机号{phone}",
            "我的订单现在处理到哪一步了",
            "这个订单是不是已经完成了",
            "订单详情能帮我看一下吗",
            "我想查一下刚才下的订单",
        ],
        "slots": {
            "order_id": ["OD20250001", "OD20250002", "OD20251234", "OD20258888"],
            "phone": ["13800000001", "13800000002", "13912345678"],
        }
    },
    "return_refund": {
        "templates": [
            "我想退货",
            "我要申请退款",
            "签收{days}天了不想要了可以退吗",
            "商品{problem}了我要退掉",
            "怎么申请退货",
            "帮我办理退货申请",
            "这个东西不想要了能退吗",
            "七天无理由退货怎么操作",
            "退货运费谁承担",
            "退货后多久能退款",
        ],
        "slots": {
            "days": ["1", "2", "3", "5", "7"],
            "problem": ["破损", "坏", "少件", "有质量问题"],
        }
    },
    "exchange_after_sale": {
        "templates": [
            "我想换货",
            "{reason}可以换货吗",
            "颜色发错了我要换一个",
            "尺码不合适能不能换",
            "型号不对怎么换货",
            "商品规格不对想换货",
            "能不能换成{size}",
            "收到的不是我买的颜色",
            "换货需要多久",
            "换货运费谁承担",
        ],
        "slots": {
            "reason": ["尺码不合适", "颜色不对", "型号发错", "规格发错"],
            "size": ["大一号", "小一号", "黑色", "白色"],
        }
    },
    "invoice_query": {
        "templates": [
            "我要开发票",
            "怎么申请电子发票",
            "发票抬头可以写公司吗",
            "企业发票需要什么信息",
            "税号在哪里填写",
            "订单完成后还能开发票吗",
            "发票什么时候能开出来",
            "个人发票和企业发票有什么区别",
            "发票邮箱可以改吗",
            "帮我申请一下发票",
        ],
        "slots": {}
    },
    "product_consult": {
        "templates": [
            "这个商品还有库存吗",
            "这款商品有什么规格",
            "这个数码配件支持保修吗",
            "平台主要卖哪些商品",
            "商品页面显示有库存是真的吗",
            "这个商品适合什么场景",
            "这个耳机有什么颜色",
            "家居用品支持七天无理由吗",
            "美妆个护商品能退吗",
            "这个商品保修范围是什么",
        ],
        "slots": {}
    },
    "human_transfer": {
        "templates": [
            "我要转人工",
            "帮我接人工客服",
            "这个机器人解决不了",
            "我要找真人客服",
            "请让人工客服处理",
            "我要投诉，转人工",
            "给我人工客服",
            "我不想和机器人说了",
            "让真人联系我",
            "这个问题需要人工处理",
        ],
        "slots": {}
    },
}


def fill_template(template, slots):
    text = template

    for key, values in slots.items():
        if "{" + key + "}" in text:
            text = text.replace("{" + key + "}", random.choice(values))

    return text


def generate_samples_per_intent(intent, config, n=50):
    samples = []
    seen = set()
    templates = config["templates"]
    slots = config["slots"]

    attempt = 0

    while len(samples) < n and attempt < 500:
        attempt += 1
        template = random.choice(templates)
        text = fill_template(template, slots)

        # 加一些自然口语前后缀，增加真实感
        prefixes = ["", "", "", "你好，", "麻烦问一下，", "请问，"]
        suffixes = ["", "", "", "谢谢", "帮我看下", "怎么处理"]

        candidate = random.choice(prefixes) + text + random.choice(suffixes)

        if candidate in seen:
            continue

        seen.add(candidate)

        samples.append({
            "text": candidate,
            "label": intent
        })

    if len(samples) < n:
        raise RuntimeError(f"{intent} only generated {len(samples)} samples")

    return samples


def main():
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    all_rows = []
    idx = 1

    for intent, config in INTENT_CONFIG.items():
        rows = generate_samples_per_intent(intent, config, n=50)

        for row in rows:
            all_rows.append({
                "id": f"intent_large_{idx:04d}",
                "text": row["text"],
                "label": row["label"]
            })
            idx += 1

    random.shuffle(all_rows)

    with OUTPUT_PATH.open("w", encoding="utf-8") as f:
        for row in all_rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")

    counter = Counter(row["label"] for row in all_rows)

    print(f"Saved: {OUTPUT_PATH}")
    print(f"Total: {len(all_rows)}")
    print("Class distribution:")

    for label, count in sorted(counter.items()):
        print(f"  {label}: {count}")


if __name__ == "__main__":
    main()
