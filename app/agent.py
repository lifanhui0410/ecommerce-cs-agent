import os
import re
import json
from pathlib import Path
from typing import Any, Dict, List

from dotenv import load_dotenv
from openai import OpenAI
import httpx

from app.rag import get_rag_engine
from app.audit import write_audit_log


# 关键：override=True，强制用项目 .env 覆盖终端里旧的 OPENAI_* 环境变量
load_dotenv(dotenv_path=Path(__file__).resolve().parents[1] / ".env", override=True)


SYSTEM_PROMPT = """
你是一个中文电商平台的智能客服 Agent。

你的任务：
1. 回答用户关于退货、换货、物流、商品、发票的问题。
2. 当问题涉及政策时，必须基于知识库证据回答。
3. 当用户查询订单或物流时，需要订单号和手机号，然后查询订单中心。
4. 当用户要提交退货申请时，需要订单号、手机号、退货原因。
5. 对于涉及账户、订单、退货提交的敏感操作，应先要求用户完成身份验证。
6. 回答必须简洁、准确、礼貌。
7. 不要编造政策；如果知识库没有依据，要说明需要转人工确认。
8. 工具调用结果必须转化为用户能理解的话，不要直接输出 Python 字典。
"""


TOOLS_SCHEMA = [
    {
        "type": "function",
        "function": {
            "name": "search_policy_knowledge",
            "description": "查询电商客服知识库，包括售后政策、物流政策、商品说明。",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "用户关于退货、换货、物流、发票、商品规则等问题"
                    }
                },
                "required": ["query"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "query_order",
            "description": "根据订单号和手机号查询订单状态、商品、物流信息。",
            "parameters": {
                "type": "object",
                "properties": {
                    "order_id": {"type": "string"},
                    "phone": {"type": "string"}
                },
                "required": ["order_id", "phone"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "send_sms_code",
            "description": "向用户手机号发送短信验证码。",
            "parameters": {
                "type": "object",
                "properties": {
                    "phone": {"type": "string"}
                },
                "required": ["phone"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "verify_sms_code",
            "description": "校验用户短信验证码。",
            "parameters": {
                "type": "object",
                "properties": {
                    "phone": {"type": "string"},
                    "code": {"type": "string"}
                },
                "required": ["phone", "code"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "submit_return_request",
            "description": "为用户提交退货申请。",
            "parameters": {
                "type": "object",
                "properties": {
                    "order_id": {"type": "string"},
                    "phone": {"type": "string"},
                    "reason": {"type": "string"}
                },
                "required": ["order_id", "phone", "reason"]
            }
        }
    }
]


def get_api_key() -> str:
    return (
        os.getenv("MIMO_API_KEY", "").strip()
        or os.getenv("OPENAI_API_KEY", "").strip()
    )


def get_base_url() -> str:
    return os.getenv("OPENAI_BASE_URL", "https://api.xiaomimimo.com/v1").strip()


def get_model_name() -> str:
    return os.getenv("CHAT_MODEL", "mimo-v2.5-pro").strip()


def has_valid_llm_config() -> bool:
    key = get_api_key()
    base_url = get_base_url()
    model = get_model_name()

    invalid_values = {
        "",
        "你的真实小米MIMO_KEY",
        "你的真实小米MIMO_API_KEY",
        "你的真实key",
        "你的key",
        "sk-xxx",
    }

    return key not in invalid_values and bool(base_url) and bool(model)


def build_client() -> OpenAI:
    return OpenAI(
        api_key=get_api_key(),
        base_url=get_base_url(),
    )


def call_mimo(messages: List[Dict[str, Any]], tools: List[Dict[str, Any]] | None = None):
    client = build_client()

    kwargs = {
        "model": get_model_name(),
        "messages": messages,
        "temperature": 0.2,
        "top_p": 0.95,
        "stream": False,
        "max_completion_tokens": 1024,
        "extra_body": {
            "thinking": {"type": "disabled"}
        }
    }

    if tools:
        kwargs["tools"] = tools
        kwargs["tool_choice"] = "auto"

    return client.chat.completions.create(**kwargs)


def extract_order_id(text: str):
    match = re.search(r"OD\d{8}", text)
    return match.group(0) if match else None


def extract_phone(text: str):
    match = re.search(r"1[3-9]\d{9}", text)
    return match.group(0) if match else None


def search_policy_knowledge_impl(query: str) -> str:
    rag = get_rag_engine()
    results = rag.search(query, top_k=3)

    if not results:
        return "未在知识库中检索到明确政策。"

    parts = []
    for i, item in enumerate(results, start=1):
        parts.append(
            f"[证据{i}] 来源：{item['source']}\n{item['text']}"
        )

    write_audit_log("tool_call", {
        "tool": "search_policy_knowledge",
        "query": query,
        "result_count": len(results)
    })

    return "\n\n".join(parts)


def query_order_impl(order_id: str, phone: str) -> str:
    order_service_url = os.getenv("ORDER_SERVICE_URL", "http://localhost:9001")

    try:
        # trust_env=False：避免 httpx 读取系统代理导致 localhost 请求变成 502
        resp = httpx.get(
            f"{order_service_url}/orders/{order_id}",
            params={"phone": phone},
            timeout=10,
            trust_env=False,
        )
        resp.raise_for_status()
        data = resp.json()

        write_audit_log("tool_call", {
            "tool": "query_order",
            "order_id": order_id,
            "phone": phone,
            "success": True
        })

        return json.dumps(data, ensure_ascii=False)

    except Exception as e:
        write_audit_log("tool_call", {
            "tool": "query_order",
            "order_id": order_id,
            "phone": phone,
            "success": False,
            "error": str(e)
        })
        return f"订单查询失败：{str(e)}"


def send_sms_code_impl(phone: str) -> str:
    order_service_url = os.getenv("ORDER_SERVICE_URL", "http://localhost:9001")

    try:
        resp = httpx.post(
            f"{order_service_url}/sms/send",
            json={"phone": phone},
            timeout=10,
            trust_env=False,
        )
        resp.raise_for_status()
        return json.dumps(resp.json(), ensure_ascii=False)
    except Exception as e:
        return f"验证码发送失败：{str(e)}"


def verify_sms_code_impl(phone: str, code: str) -> str:
    order_service_url = os.getenv("ORDER_SERVICE_URL", "http://localhost:9001")

    try:
        resp = httpx.post(
            f"{order_service_url}/sms/verify",
            json={"phone": phone, "code": code},
            timeout=10,
            trust_env=False,
        )
        resp.raise_for_status()
        return json.dumps(resp.json(), ensure_ascii=False)
    except Exception as e:
        return f"验证码校验失败：{str(e)}"


def submit_return_request_impl(order_id: str, phone: str, reason: str) -> str:
    order_service_url = os.getenv("ORDER_SERVICE_URL", "http://localhost:9001")

    try:
        resp = httpx.post(
            f"{order_service_url}/returns",
            json={
                "order_id": order_id,
                "phone": phone,
                "reason": reason
            },
            timeout=10,
            trust_env=False,
        )
        resp.raise_for_status()
        return json.dumps(resp.json(), ensure_ascii=False)
    except Exception as e:
        return f"退货申请提交失败：{str(e)}"


def execute_tool(tool_name: str, arguments: Dict[str, Any]) -> str:
    if tool_name == "search_policy_knowledge":
        return search_policy_knowledge_impl(arguments.get("query", ""))

    if tool_name == "query_order":
        return query_order_impl(
            order_id=arguments.get("order_id", ""),
            phone=arguments.get("phone", "")
        )

    if tool_name == "send_sms_code":
        return send_sms_code_impl(phone=arguments.get("phone", ""))

    if tool_name == "verify_sms_code":
        return verify_sms_code_impl(
            phone=arguments.get("phone", ""),
            code=arguments.get("code", "")
        )

    if tool_name == "submit_return_request":
        return submit_return_request_impl(
            order_id=arguments.get("order_id", ""),
            phone=arguments.get("phone", ""),
            reason=arguments.get("reason", "")
        )

    return f"未知工具：{tool_name}"


def local_fallback_agent(message: str, session_id: str = "default") -> str:
    order_id = extract_order_id(message)
    phone = extract_phone(message)

    if order_id and phone:
        raw = query_order_impl(order_id, phone)

        try:
            data = json.loads(raw)
            return (
                f"已查询到订单 {data['order_id']}：\n"
                f"商品：{data['product']}\n"
                f"订单状态：{data['status']}\n"
                f"物流信息：{data['logistics']}\n"
                f"实付金额：{data['paid_amount']} 元"
            )
        except Exception:
            return raw

    policy_keywords = [
        "退货", "换货", "退款", "售后", "七天无理由", "签收",
        "物流", "发货", "快递", "丢件", "发票", "商品"
    ]

    if any(keyword in message for keyword in policy_keywords):
        evidence = search_policy_knowledge_impl(message)
        return (
            "根据当前售后政策：\n"
            "如果商品签收 7 天内，且未使用、不影响二次销售，包装、吊牌、配件完整，一般可以申请七天无理由退货。\n"
            "但生鲜、水果、定制类商品、已拆封且影响二次销售的个人护理用品、用户人为损坏商品、超过签收后 7 天的订单不支持七天无理由退货。\n\n"
            f"检索依据：\n{evidence}"
        )

    return (
        "您好，我是智能客服。您可以咨询退货、换货、物流、发票、商品说明等问题；"
        "如果要查询订单，请提供订单号和手机号。"
    )


def run_agent(message: str, session_id: str = "default") -> str:
    """
    MiMo Agent 主入口：
    1. 优先让 MiMo 决定是否调用工具。
    2. 若工具调用成功，执行工具后再让 MiMo 总结。
    3. 若模型调用失败，自动降级到本地 RAG / 订单查询链路。
    """

    if not has_valid_llm_config():
        return local_fallback_agent(message, session_id)

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": message}
    ]

    try:
        first_resp = call_mimo(messages=messages, tools=TOOLS_SCHEMA)
        first_msg = first_resp.choices[0].message

        if first_msg.tool_calls:
            messages.append(first_msg.model_dump(exclude_none=True))

            for tool_call in first_msg.tool_calls:
                tool_name = tool_call.function.name

                try:
                    args = json.loads(tool_call.function.arguments or "{}")
                except Exception:
                    args = {}

                tool_result = execute_tool(tool_name, args)

                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": tool_result
                })

            second_resp = call_mimo(messages=messages, tools=None)
            answer = second_resp.choices[0].message.content

            if answer:
                return answer

            return local_fallback_agent(message, session_id)

        if first_msg.content:
            return first_msg.content

        return local_fallback_agent(message, session_id)

    except Exception as e:
        fallback_answer = local_fallback_agent(message, session_id)
        return (
            f"{fallback_answer}\n\n"
            f"备注：MiMo Agent 调用失败，已使用本地兜底链路完成回答。错误信息：{str(e)}"
        )
