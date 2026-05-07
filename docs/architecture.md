# 系统架构图

```mermaid
flowchart TD
    U[用户 / Web UI] --> API[FastAPI /chat]

    API --> IR[Qwen2.5 LoRA 意图路由器]
    IR -->|return_refund| FSM[Redis + FSM 退货流程]
    IR -->|policy/product/invoice| AGENT[MiMo Agent]
    IR -->|order/logistics| AGENT

    FSM --> REDIS[(Redis Session Store)]
    FSM --> ORDER[Mock Order Service]
    FSM --> SMS[SMS Verify Service]
    FSM --> RETURN[Return Submit Service]

    AGENT --> RAG[RAG Policy Knowledge]
    AGENT --> TOOLS[Function Calling Tools]
    TOOLS --> ORDER
    TOOLS --> SMS
    TOOLS --> RETURN

    RAG --> KB[售后政策 / 物流政策 / 商品说明]
    AGENT --> AUDIT[Audit Log]
    FSM --> AUDIT

    subgraph FineTune[意图分类微调]
        DATA[1200 SFT Train + 140 Valid + 350 Test]
        QWEN[Qwen2.5-0.5B-Instruct]
        LORA[MLX-LM LoRA Adapter]
        DATA --> QWEN --> LORA --> IR
    end
```

## 核心说明

- `/chat` 请求先进入 Qwen2.5 LoRA 意图路由器。
- 如果识别到明确退货流程，进入 Redis + FSM。
- 普通知识问答和订单查询交给 Agent 与工具层处理。
- 订单查询、短信验证、退货提交均通过 RESTful mock service 模拟。
- 所有关键工具调用和路由结果写入审计日志。
