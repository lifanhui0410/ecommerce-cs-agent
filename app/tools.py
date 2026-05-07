import os
import httpx
from langchain_core.tools import tool

from app.audit import write_audit_log
from app.rag import get_rag_engine


ORDER_SERVICE_URL = os.getenv("ORDER_SERVICE_URL", "http://localhost:9001")


@tool
def search_policy_knowledge(query: str) -> str:
    """
    查询电商客服知识库，包括售后政策、物流政策、商品说明。
    当用户询问退货、换货、物流、发票、商品规则时使用。
    """
    rag = get_rag_engine()
    results = rag.search(query, top_k=3)

    answer_parts = []
    for i, item in enumerate(results, start=1):
        answer_parts.append(
            f"[证据{i}] 来源：{item['source']}\n内容：{item['text']}"
        )

    write_audit_log("tool_call", {
        "tool": "search_policy_knowledge",
        "query": query,
        "result_count": len(results)
    })

    return "\n\n".join(answer_parts)


@tool
def query_order(order_id: str, phone: str) -> str:
    """
    根据订单号和手机号查询订单状态、商品、物流信息。
    用户询问订单状态、物流进度时使用。
    """
    url = f"{ORDER_SERVICE_URL}/orders/{order_id}"

    try:
        resp = httpx.get(url, params={"phone": phone}, timeout=10)
        resp.raise_for_status()
        data = resp.json()

        write_audit_log("tool_call", {
            "tool": "query_order",
            "order_id": order_id,
            "phone": phone,
            "success": True
        })

        return str(data)

    except Exception as e:
        write_audit_log("tool_call", {
            "tool": "query_order",
            "order_id": order_id,
            "phone": phone,
            "success": False,
            "error": str(e)
        })
        return f"订单查询失败：{str(e)}"


@tool
def send_sms_code(phone: str) -> str:
    """
    向用户手机号发送短信验证码。
    当用户需要身份验证时使用。
    """
    try:
        resp = httpx.post(
            f"{ORDER_SERVICE_URL}/sms/send",
            json={"phone": phone},
            timeout=10
        )
        resp.raise_for_status()
        data = resp.json()

        write_audit_log("tool_call", {
            "tool": "send_sms_code",
            "phone": phone,
            "success": True
        })

        return str(data)

    except Exception as e:
        return f"验证码发送失败：{str(e)}"


@tool
def verify_sms_code(phone: str, code: str) -> str:
    """
    校验用户短信验证码。
    """
    try:
        resp = httpx.post(
            f"{ORDER_SERVICE_URL}/sms/verify",
            json={"phone": phone, "code": code},
            timeout=10
        )
        resp.raise_for_status()
        data = resp.json()

        write_audit_log("tool_call", {
            "tool": "verify_sms_code",
            "phone": phone,
            "verified": data.get("verified", False)
        })

        return str(data)

    except Exception as e:
        return f"验证码校验失败：{str(e)}"


@tool
def submit_return_request(order_id: str, phone: str, reason: str) -> str:
    """
    为用户提交退货申请。
    用户明确要退货，并且已提供订单号、手机号、退货原因时使用。
    """
    try:
        resp = httpx.post(
            f"{ORDER_SERVICE_URL}/returns",
            json={
                "order_id": order_id,
                "phone": phone,
                "reason": reason
            },
            timeout=10
        )
        resp.raise_for_status()
        data = resp.json()

        write_audit_log("tool_call", {
            "tool": "submit_return_request",
            "order_id": order_id,
            "phone": phone,
            "reason": reason,
            "success": data.get("success", False)
        })

        return str(data)

    except Exception as e:
        return f"退货申请提交失败：{str(e)}"


CUSTOMER_SERVICE_TOOLS = [
    search_policy_knowledge,
    query_order,
    send_sms_code,
    verify_sms_code,
    submit_return_request,
]