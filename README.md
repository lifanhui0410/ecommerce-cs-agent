# 智能电商客服 Agent 系统

## 项目简介

本项目是一个面向中文电商高频客服场景的智能客服 Agent 系统，覆盖政策问答、订单查询、退货申请、短信验证、意图分类和模型微调等能力。

系统采用：

```txt
Qwen LoRA 意图路由
+ RAG 知识库问答
+ Function Calling 工具调用
+ Redis 会话状态
+ FSM 有限状态机
+ FastAPI Web UI
```

## 核心能力

- 售后政策问答
- 物流 / 订单查询
- Redis + FSM 多轮退货流程
- 短信验证码验证
- 退货申请提交
- Qwen2.5 LoRA 意图分类
- Web UI 交互演示
- 评测脚本和微调脚本

## 一键启动

```zsh
cd ~/projects/ecommerce-cs-agent
./start_web.sh
```

打开：

```txt
http://localhost:8000/ui
```

## 停止服务

```zsh
./stop_web.sh
```

## 测试数据

```txt
订单号：OD20250001
手机号：13800000001
验证码：123456
```

## API

### 健康检查

```zsh
curl http://localhost:8000/health
```

### 意图识别

```zsh
curl -X POST http://localhost:8000/intent \
  -H "Content-Type: application/json" \
  -d '{"message":"我要转人工"}'
```

### 对话

```zsh
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"session_id":"u001","message":"帮我查一下订单 OD20250001，手机号 13800000001"}'
```

## 架构图

详见：

```txt
docs/architecture.md
```

## 演示脚本

详见：

```txt
docs/demo_script.md
```

## 简历描述

详见：

```txt
docs/resume_final.md
```

## 微调结果

- Base Model：Qwen/Qwen2.5-0.5B-Instruct
- Method：LoRA
- Tool：MLX-LM
- Train：1200
- Valid：140
- Test：350
- Test Accuracy：99%+
- Adapter：adapters/qwen25_05b_intent_lora

## 说明

当前项目为本地可复现的简历项目版本。生产环境需要接入真实客服日志、真实订单系统，并重新评测线上指标。
