import os
import re
import json
from typing import Dict, Any, Optional

import httpx

from app.session_store import session_store
from app.audit import write_audit_log


ORDER_SERVICE_URL = os.getenv("ORDER_SERVICE_URL", "http://localhost:9001")


RETURN_INTENT_KEYWORDS = [
    "我要退货",
    "申请退货",
    "办理退货",
    "帮我退货",
    "退货申请",
    "提交退货",
    "我要退款退货",
]


RESET_KEYWORDS = [
    "/reset",
    "重置会话",
    "取消退货",
    "退出流程",
    "重新开始",
]


def extract_order_id(text: str) -> Optional[str]:
    match = re.search(r"OD\d{8}", text)
    return match.group(0) if match else None


def extract_phone(text: str) -> Optional[str]:
    match = re.search(r"1[3-9]\d{9}", text)
    return match.group(0) if match else None


def extract_sms_code(text: str) -> Optional[str]:
    match = re.search(r"\b\d{6}\b", text)
    return match.group(0) if match else None


def has_return_intent(text: str) -> bool:
    return any(keyword in text for keyword in RETURN_INTENT_KEYWORDS)


def has_reset_intent(text: str) -> bool:
    return any(keyword in text for keyword in RESET_KEYWORDS)


def is_confirm(text: str) -> bool:
    confirm_keywords = [
        "确认",
        "确认提交",
        "确认退货",
        "是的",
        "提交",
        "同意",
        "继续",
    ]
    return any(keyword in text for keyword in confirm_keywords)


def is_reject(text: str) -> bool:
    reject_keywords = [
        "取消",
        "不退了",
        "不要了",
        "先不",
        "否",
    ]
    return any(keyword in text for keyword in reject_keywords)


def query_order(order_id: str, phone: str) -> Dict[str, Any]:
    resp = httpx.get(
        f"{ORDER_SERVICE_URL}/orders/{order_id}",
        params={"phone": phone},
        timeout=10,
        trust_env=False,
    )
    resp.raise_for_status()
    return resp.json()


def send_sms(phone: str) -> Dict[str, Any]:
    resp = httpx.post(
        f"{ORDER_SERVICE_URL}/sms/send",
        json={"phone": phone},
        timeout=10,
        trust_env=False,
    )
    resp.raise_for_status()
    return resp.json()


def verify_sms(phone: str, code: str) -> Dict[str, Any]:
    resp = httpx.post(
        f"{ORDER_SERVICE_URL}/sms/verify",
        json={
            "phone": phone,
            "code": code,
        },
        timeout=10,
        trust_env=False,
    )
    resp.raise_for_status()
    return resp.json()


def submit_return(order_id: str, phone: str, reason: str) -> Dict[str, Any]:
    resp = httpx.post(
        f"{ORDER_SERVICE_URL}/returns",
        json={
            "order_id": order_id,
            "phone": phone,
            "reason": reason,
        },
        timeout=10,
        trust_env=False,
    )
    resp.raise_for_status()
    return resp.json()


class ReturnFSM:
    """
    退货流程有限状态机。

    状态：
    - WAIT_ORDER_INFO：等待订单号和手机号
    - WAIT_REASON：等待退货原因
    - WAIT_SMS_CODE：等待短信验证码
    - WAIT_CONFIRM：等待用户确认提交退货
    """

    def handle(self, session_id: str, message: str) -> Optional[str]:
        message = message.strip()

        if has_reset_intent(message):
            session_store.delete(session_id)
            write_audit_log("fsm_reset", {
                "session_id": session_id,
                "message": message,
            })
            return "已重置当前会话。您可以重新开始咨询或重新发起退货申请。"

        state_data = session_store.get(session_id)

        if not state_data:
            if not has_return_intent(message):
                return None

            return self._start_return_flow(session_id, message)

        if state_data.get("flow") != "return":
            return None

        state = state_data.get("state")

        if state == "WAIT_ORDER_INFO":
            return self._handle_wait_order_info(session_id, message, state_data)

        if state == "WAIT_REASON":
            return self._handle_wait_reason(session_id, message, state_data)

        if state == "WAIT_SMS_CODE":
            return self._handle_wait_sms_code(session_id, message, state_data)

        if state == "WAIT_CONFIRM":
            return self._handle_wait_confirm(session_id, message, state_data)

        session_store.delete(session_id)
        return None

    def _start_return_flow(self, session_id: str, message: str) -> str:
        order_id = extract_order_id(message)
        phone = extract_phone(message)

        state_data = {
            "flow": "return",
            "state": "WAIT_ORDER_INFO",
            "order_id": order_id,
            "phone": phone,
            "reason": None,
            "order_snapshot": None,
        }

        session_store.set(session_id, state_data)

        write_audit_log("fsm_start", {
            "session_id": session_id,
            "flow": "return",
            "message": message,
        })

        if order_id and phone:
            return self._handle_wait_order_info(session_id, message, state_data)

        return (
            "好的，我来帮您办理退货申请。\n\n"
            "请您提供以下信息：\n"
            "1. 订单号，例如 OD20250001\n"
            "2. 下单手机号，例如 13800000001\n\n"
            "您可以直接回复：OD20250001，13800000001"
        )

    def _handle_wait_order_info(
        self,
        session_id: str,
        message: str,
        state_data: Dict[str, Any]
    ) -> str:
        order_id = extract_order_id(message) or state_data.get("order_id")
        phone = extract_phone(message) or state_data.get("phone")

        if not order_id or not phone:
            state_data["state"] = "WAIT_ORDER_INFO"
            state_data["order_id"] = order_id
            state_data["phone"] = phone
            session_store.set(session_id, state_data)

            missing = []
            if not order_id:
                missing.append("订单号")
            if not phone:
                missing.append("下单手机号")

            return (
                f"还需要补充：{'、'.join(missing)}。\n"
                "请回复订单号和手机号，例如：OD20250001，13800000001"
            )

        try:
            order = query_order(order_id, phone)
        except Exception as e:
            return (
                "订单查询失败，请检查订单号和手机号是否正确。\n"
                f"错误信息：{str(e)}\n\n"
                "请重新回复订单号和手机号，例如：OD20250001，13800000001"
            )

        state_data["order_id"] = order_id
        state_data["phone"] = phone
        state_data["order_snapshot"] = order
        state_data["state"] = "WAIT_REASON"
        session_store.set(session_id, state_data)

        write_audit_log("fsm_order_confirmed", {
            "session_id": session_id,
            "order_id": order_id,
            "phone": phone,
            "order": order,
        })

        return (
            "已查询到您的订单信息：\n\n"
            f"订单号：{order['order_id']}\n"
            f"商品：{order['product']}\n"
            f"订单状态：{order['status']}\n"
            f"物流信息：{order['logistics']}\n"
            f"实付金额：{order['paid_amount']} 元\n\n"
            "请说明您的退货原因，例如：不想要了、商品质量问题、尺码不合适。"
        )

    def _handle_wait_reason(
        self,
        session_id: str,
        message: str,
        state_data: Dict[str, Any]
    ) -> str:
        reason = message.strip()

        if len(reason) < 2:
            return "请简单说明退货原因，例如：不想要了、商品质量问题、尺码不合适。"

        state_data["reason"] = reason

        phone = state_data.get("phone")

        try:
            sms_result = send_sms(phone)
        except Exception as e:
            return (
                "短信验证码发送失败，请稍后重试。\n"
                f"错误信息：{str(e)}"
            )

        state_data["state"] = "WAIT_SMS_CODE"
        state_data["mock_code"] = sms_result.get("mock_code")
        session_store.set(session_id, state_data)

        write_audit_log("fsm_sms_sent", {
            "session_id": session_id,
            "phone": phone,
            "mock_code": sms_result.get("mock_code"),
        })

        mock_code = sms_result.get("mock_code")

        return (
            "为了保障账户安全，需要先完成短信验证。\n\n"
            f"验证码已发送到手机号：{phone}\n"
            f"演示环境验证码：{mock_code}\n\n"
            "请回复 6 位验证码。"
        )

    def _handle_wait_sms_code(
        self,
        session_id: str,
        message: str,
        state_data: Dict[str, Any]
    ) -> str:
        code = extract_sms_code(message)

        if not code:
            return "请回复 6 位短信验证码。"

        phone = state_data.get("phone")

        try:
            verify_result = verify_sms(phone, code)
        except Exception as e:
            return (
                "验证码校验失败，请稍后重试。\n"
                f"错误信息：{str(e)}"
            )

        if not verify_result.get("verified"):
            return (
                "验证码不正确，请重新输入。\n"
                "如果验证码过期，可以回复“取消退货”后重新发起流程。"
            )

        state_data["state"] = "WAIT_CONFIRM"
        session_store.set(session_id, state_data)

        order = state_data.get("order_snapshot", {})
        reason = state_data.get("reason")

        write_audit_log("fsm_sms_verified", {
            "session_id": session_id,
            "phone": phone,
            "verified": True,
        })

        return (
            "身份验证成功。请确认是否提交退货申请：\n\n"
            f"订单号：{order.get('order_id')}\n"
            f"商品：{order.get('product')}\n"
            f"实付金额：{order.get('paid_amount')} 元\n"
            f"退货原因：{reason}\n\n"
            "确认提交请回复：确认退货\n"
            "取消流程请回复：取消退货"
        )

    def _handle_wait_confirm(
        self,
        session_id: str,
        message: str,
        state_data: Dict[str, Any]
    ) -> str:
        if is_reject(message):
            session_store.delete(session_id)
            write_audit_log("fsm_return_cancelled", {
                "session_id": session_id,
            })
            return "已取消本次退货申请流程。"

        if not is_confirm(message):
            return "请回复“确认退货”提交申请，或回复“取消退货”结束流程。"

        order_id = state_data.get("order_id")
        phone = state_data.get("phone")
        reason = state_data.get("reason")

        try:
            result = submit_return(order_id, phone, reason)
        except Exception as e:
            return (
                "退货申请提交失败，请稍后重试或转人工客服。\n"
                f"错误信息：{str(e)}"
            )

        session_store.delete(session_id)

        write_audit_log("fsm_return_submitted", {
            "session_id": session_id,
            "order_id": order_id,
            "phone": phone,
            "reason": reason,
            "result": result,
        })

        if result.get("success"):
            return (
                "退货申请已提交成功。\n\n"
                f"退货单号：{result.get('return_id')}\n"
                f"关联订单：{result.get('order_id')}\n"
                f"处理说明：{result.get('message')}\n\n"
                "请保持商品完好，等待平台审核。"
            )

        return (
            "退货申请暂未提交成功。\n"
            f"原因：{result.get('message', '未知原因')}"
        )


return_fsm = ReturnFSM()
