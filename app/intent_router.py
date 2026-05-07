import os
from pathlib import Path
from typing import Dict, Any

from dotenv import load_dotenv


load_dotenv(dotenv_path=Path(__file__).resolve().parents[1] / ".env", override=True)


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


def normalize_prediction(raw_output: str) -> str:
    text = str(raw_output).strip()
    text = text.replace("`", "").replace("\n", " ").replace("\t", " ").strip()

    label_positions = []

    for label in LABELS:
        pos = text.rfind(label)
        if pos >= 0:
            label_positions.append((pos, label))

    if label_positions:
        label_positions.sort(reverse=True)
        return label_positions[0][1]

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


class QwenLoRAIntentRouter:
    def __init__(self):
        self.model_name = os.getenv("INTENT_MODEL", "Qwen/Qwen2.5-0.5B-Instruct")
        self.adapter_path = os.getenv("INTENT_ADAPTER_PATH", "adapters/qwen25_05b_intent_lora")
        self.model = None
        self.tokenizer = None
        self.loaded = False

    def load_model(self):
        if self.loaded:
            return

        from mlx_lm import load

        self.model, self.tokenizer = load(
            self.model_name,
            adapter_path=self.adapter_path,
        )

        self.loaded = True

    def build_prompt(self, text: str) -> str:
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

        try:
            return self.tokenizer.apply_chat_template(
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

    def classify(self, text: str) -> Dict[str, Any]:
        self.load_model()

        from mlx_lm import generate

        prompt = self.build_prompt(text)

        raw_output = generate(
            self.model,
            self.tokenizer,
            prompt=prompt,
            max_tokens=10,
            verbose=False,
        )

        intent = normalize_prediction(raw_output)

        if intent not in LABELS:
            raise RuntimeError(f"invalid intent output: {raw_output}")

        return {
            "intent": intent,
            "source": "qwen_lora",
            "raw_output": str(raw_output).strip(),
            "model": self.model_name,
            "adapter_path": self.adapter_path,
        }


qwen_router = QwenLoRAIntentRouter()


def rule_classify(text: str) -> str:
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

    explicit_logistics_subjects = ["物流", "快递", "包裹", "货物"]
    explicit_logistics_actions = ["到哪", "进度", "没更新", "送到", "派送", "运输", "发货"]

    order_keywords = [
        "查订单", "查询订单", "订单状态", "订单信息", "订单详情",
        "订单号", "付款成功", "处理到哪一步", "刚才下的订单",
        "确认一下订单", "看一下订单"
    ]

    logistics_keywords = [
        "物流", "快递", "包裹", "货物", "派送", "运输",
        "发货", "送到", "到哪", "没更新", "进度"
    ]

    return_keywords = [
        "退货", "退款", "退掉", "不想要", "七天无理由",
        "申请退款", "办理退货", "能退吗", "退货运费", "多久能退款"
    ]

    product_keywords = [
        "商品", "库存", "规格", "保修", "型号", "数码配件",
        "主要卖", "颜色", "家居用品", "美妆", "保修范围",
        "适合什么场景"
    ]

    if has_any(human_keywords):
        return "human_transfer"

    if has_any(invoice_keywords):
        return "invoice_query"

    if has_any(exchange_keywords):
        return "exchange_after_sale"

    if has_any(product_specific_keywords) and has_any(product_return_like_keywords):
        return "product_consult"

    if has_any(explicit_logistics_subjects) and has_any(explicit_logistics_actions):
        return "logistics_query"

    if has_any(order_keywords):
        return "order_query"

    if "订单" in t and has_any(["状态", "信息", "详情", "处理", "付款", "查询", "确认", "看一下", "处理到哪一步"]):
        return "order_query"

    if has_any(logistics_keywords):
        return "logistics_query"

    if has_any(return_keywords):
        return "return_refund"

    if has_any(product_keywords):
        return "product_consult"

    if "订单" in t:
        return "order_query"

    return "product_consult"



def is_general_chat(text: str) -> bool:
    t = (
        text.lower()
        .replace(" ", "")
        .replace("，", "")
        .replace(",", "")
        .replace("？", "")
        .replace("?", "")
    )

    general_chat_keywords = [
        "你好",
        "您好",
        "在吗",
        "我想聊天",
        "聊聊天",
        "随便聊聊",
        "陪我聊天",
        "你是谁",
        "介绍一下自己",
        "你能做什么",
        "客服你好",
        "hello",
        "hi",
    ]

    return any(k in t for k in general_chat_keywords)

def classify_intent_detail(text: str) -> Dict[str, Any]:
    if is_general_chat(text):
        return {
            "intent": "general_chat",
            "source": "rule_precheck",
            "raw_output": "",
        }

    use_lora = os.getenv("USE_MLX_INTENT_ROUTER", "true").lower() in {"1", "true", "yes", "y"}

    if use_lora:
        try:
            return qwen_router.classify(text)
        except Exception as e:
            intent = rule_classify(text)
            return {
                "intent": intent,
                "source": "rule_fallback",
                "raw_output": "",
                "error": str(e),
            }

    intent = rule_classify(text)

    return {
        "intent": intent,
        "source": "rule",
        "raw_output": "",
    }


def classify_intent(text: str) -> str:
    return classify_intent_detail(text)["intent"]
