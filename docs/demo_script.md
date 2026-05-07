# 项目演示脚本

## 一、启动项目

```zsh
cd ~/projects/ecommerce-cs-agent
./start_web.sh
```

打开：

```txt
http://localhost:8000/ui
```

演示数据：

```txt
订单号：OD20250001
手机号：13800000001
验证码：123456
```

---

## 二、演示 1：RAG 售后政策问答

输入：

```txt
我签收商品 3 天了，不想要了，可以退货吗？
```

展示点：

- 系统识别退货退款类问题
- 返回七天无理由退货规则
- 说明退货条件和运费承担规则
- 页面底部展示 intent/router 元信息

---

## 三、演示 2：Function Calling 订单查询

输入：

```txt
帮我查一下订单 OD20250001，手机号 13800000001
```

展示点：

- 系统识别订单/物流相关意图
- 调用订单中心 mock service
- 返回商品、订单状态、物流信息、支付金额

---

## 四、演示 3：Redis + FSM 多轮退货流程

### 第 1 轮

```txt
我要退货
```

系统要求提供订单号和手机号。

### 第 2 轮

```txt
OD20250001，13800000001
```

系统查询订单并要求提供退货原因。

### 第 3 轮

```txt
不想要了
```

系统发送短信验证码。

### 第 4 轮

```txt
123456
```

系统验证身份，并要求确认提交。

### 第 5 轮

```txt
确认退货
```

系统提交退货申请并返回退货单号。

---

## 五、演示 4：查看 Redis 会话状态

在流程中间点击 UI 上的“查看状态”，或访问：

```txt
http://localhost:8000/session/web001
```

展示点：

- flow=return
- state=WAIT_SMS_CODE / WAIT_CONFIRM
- order_id
- phone
- reason
- order_snapshot

---

## 六、演示 5：Qwen LoRA 意图分类接口

```zsh
curl -X POST http://localhost:8000/intent \
  -H "Content-Type: application/json" \
  -d '{"message":"我要转人工"}'
```

预期：

```json
{
  "intent": "human_transfer",
  "source": "qwen_lora"
}
```

---

## 七、结束项目

```zsh
./stop_web.sh
```
