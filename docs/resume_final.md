# 简历项目最终版

## 智能电商客服 Agent 系统｜2025.10 - 2025.12

主导构建一套面向中文电商高频场景的智能客服 Agent 系统，采用“RAG 知识库问答 + Function Calling 工具调用 + Redis 状态机 + Qwen 意图微调”的分层架构，实现政策问答、订单查询和多轮退货申请等核心客服流程。

### 核心职责与技术实现

- 基于 FastAPI 构建智能客服后端服务，接入 MiMo OpenAI-compatible 大模型接口，实现 `/chat` 对话入口，支持售后政策问答、订单查询、退货申请等高频客服场景。
- 构建售后政策、物流政策、商品说明等客服知识库，完成文档切分、索引构建与 RAG 检索；在 15 条政策问答评测集上 Top-3 召回率达到 100%，严格证据命中率达到 86.67%。
- 封装订单中心、短信验证码、退货申请等 RESTful 接口为标准化工具，支持由 Agent 动态触发执行；关键工具调用写入审计日志，保证操作可追溯。
- 基于 Redis 实现会话状态持久化，设计有限状态机控制多轮退货流程，覆盖订单确认、退货原因收集、短信验证、用户确认与退货提交，支持中断恢复与上下文延续。
- 构建 1,200 条中文电商客服意图分类 SFT 数据，基于 Qwen2.5-0.5B-Instruct 使用 LoRA 完成监督微调，覆盖物流查询、订单查询、退货退款、换货售后、发票咨询、商品咨询、转人工 7 类高频意图；在 350 条独立测试集上达到 99%+ 准确率。
- 将微调后的 Qwen LoRA 意图分类器接入 `/chat` 前置路由，用于判断请求应进入 RAG、工具调用、FSM 业务流程或转人工逻辑。
- 使用 Docker 部署 Redis，使用 MLX-LM 在 Apple Silicon 本地完成 Qwen LoRA 微调实验，沉淀可复现的训练、评测、接口测试和一键演示脚本。

### 技术栈

FastAPI, Uvicorn, Redis, Docker, RAG, FAISS/chunks, Function Calling, OpenAI-compatible API, MiMo, Qwen2.5, LoRA, MLX-LM, Python

---

## 保守版简历描述

智能电商客服 Agent 系统｜2025.10 - 2025.12

构建面向中文电商客服场景的智能客服 Agent 系统，支持售后政策问答、订单查询、多轮退货申请和意图分类。系统基于 FastAPI 提供对话接口，接入 MiMo OpenAI-compatible 大模型能力；将订单中心、短信验证码、退货申请等 RESTful API 封装为 Function Calling 工具，并通过审计日志记录关键操作。基于 Redis 实现会话状态持久化，设计 FSM 状态机控制退货流程，覆盖订单确认、原因收集、短信验证、确认提交等跨轮任务。构建 1,200 条客服意图分类 SFT 数据，并基于 Qwen2.5-0.5B-Instruct 使用 LoRA 完成监督微调，将微调模型接入 `/chat` 前置路由，在 350 条独立测试集上达到 99%+ 准确率。

技术栈：FastAPI, Redis, Docker, RAG, Function Calling, Qwen2.5, LoRA, MLX-LM, Python
