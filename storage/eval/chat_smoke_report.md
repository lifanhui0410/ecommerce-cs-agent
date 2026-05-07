# Chat 端到端冒烟评测报告

## Summary

- Total: 4
- Passed: 3
- Pass Rate: 0.75

## Details

### smoke_health
- Status Code: 200
- Passed: True
- Expected Keywords: ['redis']
- Response Preview: {"status":"ok","redis":true}

### smoke_policy_return
- Status Code: 200
- Passed: False
- Expected Keywords: ['7天', '退货']
- Response Preview: {"session_id":"smoke_policy_001","answer":"根据平台政策，您签收商品 3 天，**在 7 天无理由退货期限内**，是可以申请退货的。\n\n**申请条件：**\n- 商品未使用、不影响二次销售\n- 包装、吊牌、配件完整\n\n**需要注意：**\n- 退货运费需由您自行承担（个人原因退货）\n- 退款将在商品寄回并通过验收后 1-3 个工作日内原路退回\n\n**不支持无理由退货的商品包括：** 生鲜、水果、鲜花、定制类商品、已拆封的个人护理用品等。\n\n请问您需要提交退货申请吗？如果需要，请提供您的**订单号**和**手机号**，我来帮您处理。"}

### smoke_order_query
- Status Code: 200
- Passed: True
- Expected Keywords: ['OD20250001', '蓝牙耳机', '已发货']
- Response Preview: {"session_id":"smoke_order_001","answer":"已为您查询到订单 **OD20250001** 的信息：\n\n- **商品**：蓝牙耳机 Pro\n- **订单状态**：已发货\n- **物流信息**：运输中，预计明天送达\n- **支付金额**：299 元\n- **是否支持退货**：是\n\n请问还有什么可以帮您的吗？"}

### smoke_return_fsm_start
- Status Code: 200
- Passed: True
- Expected Keywords: ['订单号', '手机号']
- Response Preview: {"session_id":"smoke_return_001","answer":"好的，我来帮您办理退货申请。\n\n请您提供以下信息：\n1. 订单号，例如 OD20250001\n2. 下单手机号，例如 13800000001\n\n您可以直接回复：OD20250001，13800000001"}
