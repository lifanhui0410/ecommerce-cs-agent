import json
import random
from pathlib import Path
from collections import Counter


random.seed(2026)

TRAIN_PATH = Path("data/sft/intent_train.jsonl")
VALID_PATH = Path("data/sft/intent_valid.jsonl")
TEST_PATH = Path("data/sft/intent_test.jsonl")


LABELS = [
    "logistics_query",
    "order_query",
    "return_refund",
    "exchange_after_sale",
    "invoice_query",
    "product_consult",
    "human_transfer",
]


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
            "订单{order_id}物流怎么一直不动",
            "快递停在一个地方好几天了",
            "这个包裹有没有到本地",
            "货物运输进度能帮我看一下吗",
            "派送中为什么还没收到",
            "快递员什么时候送过来",
            "物流显示已发货但没有轨迹",
            "订单的包裹现在在哪里",
            "帮我看看快递有没有丢件",
            "物流异常怎么处理",
        ],
        "slots": {
            "parcel": ["快递", "物流", "包裹", "货物"],
            "order_id": ["OD20250001", "OD20250002", "OD20251234", "OD20258888"],
            "days": ["3", "5", "7", "10"],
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
            "订单{order_id}是不是取消了",
            "订单是否已经支付成功",
            "帮我确认订单金额",
            "订单状态为什么一直没变",
            "我下单成功了吗",
            "订单{order_id}还能修改吗",
            "这个订单是不是还在处理中",
            "帮我看一下订单内容",
            "订单信息显示异常怎么办",
            "刚付款的订单在哪里看",
        ],
        "slots": {
            "order_id": ["OD20250001", "OD20250002", "OD20251234", "OD20258888"],
            "phone": ["13800000001", "13800000002", "13912345678", "13666668888"],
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
            "我买错了想退货",
            "商品不满意可以退款吗",
            "退货需要什么条件",
            "已经拆封了还能退吗",
            "质量问题怎么退款",
            "退款什么时候到账",
            "我要取消订单并退款",
            "收到货不喜欢想退",
            "退货流程怎么走",
            "申请退款一直没处理怎么办",
        ],
        "slots": {
            "days": ["1", "2", "3", "5", "7"],
            "problem": ["破损", "坏", "少件", "有质量问题", "不能正常使用"],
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
            "商家发错货了能换吗",
            "我想换同款不同颜色",
            "尺码偏小想换大一码",
            "型号买错了可以换吗",
            "换货流程怎么操作",
            "换货有没有库存限制",
            "换货需要重新下单吗",
            "配件缺失可以换货吗",
            "收到错误规格怎么处理",
            "想换一件新的",
        ],
        "slots": {
            "reason": ["尺码不合适", "颜色不对", "型号发错", "规格发错"],
            "size": ["大一号", "小一号", "黑色", "白色", "蓝色"],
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
            "发票能重新开吗",
            "发票抬头写错了怎么办",
            "电子发票在哪里下载",
            "发票能补开吗",
            "企业发票需要税号吗",
            "发票可以开专票吗",
            "发票申请失败怎么办",
            "公司报销要开发票",
            "发票金额和订单金额不一致",
            "怎么修改开票信息",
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
            "这个商品有哪些型号",
            "商品参数在哪里看",
            "这款商品质量怎么样",
            "这个商品适合送人吗",
            "库存不足还能买吗",
            "商品有什么颜色可以选",
            "这个配件适配什么型号",
            "商品规格怎么选择",
            "商品保修多久",
            "这个商品是不是正品",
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
            "转接人工服务",
            "机器人答非所问",
            "人工客服在吗",
            "我需要真人帮我处理",
            "请安排人工跟进",
            "我要找客服经理",
            "不要机器人回复",
            "让人工来解决",
            "我想投诉商家",
            "这个问题太复杂请转人工",
        ],
        "slots": {}
    },
}


PREFIXES = [
    "", "", "", "", "你好，", "请问，", "麻烦问一下，", "客服你好，", "帮我看下，"
]

SUFFIXES = [
    "", "", "", "", "谢谢", "帮我看下", "怎么处理", "麻烦尽快处理", "可以吗"
]


def fill_template(template, slots):
    text = template

    for key, values in slots.items():
        text = text.replace("{" + key + "}", random.choice(values))

    return text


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
        ],
        "text": text,
        "label": label
    }


def generate_intent_samples(intent: str, n: int):
    config = INTENT_CONFIG[intent]
    templates = config["templates"]
    slots = config["slots"]

    rows = []
    seen = set()
    attempts = 0

    while len(rows) < n and attempts < n * 50:
        attempts += 1

        template = random.choice(templates)
        text = fill_template(template, slots)

        text = random.choice(PREFIXES) + text + random.choice(SUFFIXES)

        if text in seen:
            continue

        seen.add(text)
        rows.append(make_instruction_sample(text, intent))

    if len(rows) < n:
        raise RuntimeError(f"{intent} only generated {len(rows)} samples")

    return rows


def write_jsonl(path: Path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")


def strip_eval_format(rows):
    output = []

    for i, row in enumerate(rows, start=1):
        output.append({
            "id": f"intent_test_{i:04d}",
            "text": row["text"],
            "label": row["label"]
        })

    return output


def main():
    all_rows = []

    # 每类生成 250 条，共 1750 条，再划分 train/valid/test
    for label in LABELS:
        all_rows.extend(generate_intent_samples(label, 250))

    random.shuffle(all_rows)

    train_rows = all_rows[:1200]
    valid_rows = all_rows[1200:1340]
    test_rows = all_rows[1340:1690]

    write_jsonl(TRAIN_PATH, train_rows)
    write_jsonl(VALID_PATH, valid_rows)
    write_jsonl(TEST_PATH, strip_eval_format(test_rows))

    print(f"Saved train: {TRAIN_PATH} count={len(train_rows)}")
    print(f"Saved valid: {VALID_PATH} count={len(valid_rows)}")
    print(f"Saved test: {TEST_PATH} count={len(test_rows)}")

    print("Train distribution:")
    print(Counter(row["label"] for row in train_rows))

    print("Valid distribution:")
    print(Counter(row["label"] for row in valid_rows))

    print("Test distribution:")
    print(Counter(row["label"] for row in test_rows))


if __name__ == "__main__":
    main()
