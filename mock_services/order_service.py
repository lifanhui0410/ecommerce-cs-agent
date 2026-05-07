from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from datetime import datetime
import random


app = FastAPI(title="Mock Order Service")


ORDERS = {
    "OD20250001": {
        "order_id": "OD20250001",
        "phone": "13800000001",
        "user_name": "张三",
        "product": "蓝牙耳机 Pro",
        "status": "已发货",
        "logistics": "运输中，预计明天送达",
        "paid_amount": 299,
        "can_return": True
    },
    "OD20250002": {
        "order_id": "OD20250002",
        "phone": "13800000002",
        "user_name": "李四",
        "product": "夏季短袖 T 恤",
        "status": "已签收",
        "logistics": "已签收",
        "paid_amount": 89,
        "can_return": True
    }
}

SMS_CODES = {}


class SmsSendRequest(BaseModel):
    phone: str


class SmsVerifyRequest(BaseModel):
    phone: str
    code: str


class ReturnRequest(BaseModel):
    order_id: str
    phone: str
    reason: str


@app.get("/orders/{order_id}")
def get_order(order_id: str, phone: str):
    order = ORDERS.get(order_id)

    if not order:
        raise HTTPException(status_code=404, detail="订单不存在")

    if order["phone"] != phone:
        raise HTTPException(status_code=403, detail="手机号与订单不匹配")

    return order


@app.get("/crm/customers/{phone}")
def get_customer(phone: str):
    for order in ORDERS.values():
        if order["phone"] == phone:
            return {
                "phone": phone,
                "user_name": order["user_name"],
                "level": "普通会员",
                "risk_level": "低"
            }

    raise HTTPException(status_code=404, detail="用户不存在")


@app.post("/sms/send")
def send_sms(req: SmsSendRequest):
    code = "123456"
    SMS_CODES[req.phone] = code

    return {
        "phone": req.phone,
        "mock_code": code,
        "message": "验证码已发送。演示环境直接返回验证码。"
    }


@app.post("/sms/verify")
def verify_sms(req: SmsVerifyRequest):
    real_code = SMS_CODES.get(req.phone)

    if not real_code:
        return {"verified": False, "message": "请先发送验证码"}

    if req.code != real_code:
        return {"verified": False, "message": "验证码错误"}

    return {"verified": True, "message": "身份验证成功"}


@app.post("/returns")
def create_return(req: ReturnRequest):
    order = ORDERS.get(req.order_id)

    if not order:
        raise HTTPException(status_code=404, detail="订单不存在")

    if order["phone"] != req.phone:
        raise HTTPException(status_code=403, detail="手机号与订单不匹配")

    if not order["can_return"]:
        return {
            "success": False,
            "message": "该订单当前不支持退货"
        }

    return {
        "success": True,
        "return_id": "RT" + datetime.now().strftime("%Y%m%d%H%M%S"),
        "order_id": req.order_id,
        "message": "退货申请已提交，请保持商品完好并等待审核。"
    }