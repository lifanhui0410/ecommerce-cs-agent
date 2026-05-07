from typing import Optional

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

from app.agent import run_agent
from app.fsm import return_fsm
from app.session_store import session_store
from app.intent_router import classify_intent_detail
from app.audit import write_audit_log


app = FastAPI(title="Ecommerce Customer Service Agent")


class ChatRequest(BaseModel):
    session_id: str
    message: str


class ChatResponse(BaseModel):
    session_id: str
    answer: str
    intent: Optional[str] = None
    router: Optional[str] = None


class IntentRequest(BaseModel):
    message: str


@app.get("/")
def root():
    return {
        "message": "Ecommerce Customer Service Agent is running.",
        "ui": "http://localhost:8000/ui",
        "docs": "http://localhost:8000/docs",
    }


@app.get("/health")
def health():
    redis_ok = False

    try:
        redis_ok = session_store.ping()
    except Exception:
        redis_ok = False

    return {
        "status": "ok",
        "redis": redis_ok,
    }


@app.post("/intent")
def intent(req: IntentRequest):
    return classify_intent_detail(req.message)


@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    message = req.message.strip()
    session_state = session_store.get(req.session_id)

    if session_state.get("flow") == "return" or message in {"/reset", "取消退货", "重置会话"}:
        fsm_answer = return_fsm.handle(
            session_id=req.session_id,
            message=message,
        )

        if fsm_answer is not None:
            return ChatResponse(
                session_id=req.session_id,
                answer=fsm_answer,
                intent="return_refund",
                router="fsm_active",
            )

    route = classify_intent_detail(message)
    intent = route.get("intent")
    router_source = route.get("source")

    write_audit_log("intent_route", {
        "session_id": req.session_id,
        "message": message,
        "intent": intent,
        "router": router_source,
        "raw_output": route.get("raw_output", ""),
        "error": route.get("error", ""),
    })

    if intent == "return_refund":
        fsm_answer = return_fsm.handle(
            session_id=req.session_id,
            message=message,
        )

        if fsm_answer is not None:
            return ChatResponse(
                session_id=req.session_id,
                answer=fsm_answer,
                intent=intent,
                router=router_source,
            )

    answer = run_agent(
        message=message,
        session_id=req.session_id,
    )

    return ChatResponse(
        session_id=req.session_id,
        answer=answer,
        intent=intent,
        router=router_source,
    )


@app.get("/session/{session_id}")
def get_session(session_id: str):
    return session_store.get(session_id)


@app.delete("/session/{session_id}")
def delete_session(session_id: str):
    session_store.delete(session_id)
    return {
        "deleted": True,
        "session_id": session_id,
    }


@app.get("/ui", response_class=HTMLResponse)
def chat_ui():
    return HTMLResponse(
        content="""
<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8">
  <title>智能电商客服 Agent</title>
  <style>
    body { margin:0; background:#f5f7fb; font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Microsoft YaHei",sans-serif; }
    .container { max-width:1040px; margin:0 auto; height:100vh; display:flex; flex-direction:column; }
    .header { padding:22px 24px; background:#fff; border-bottom:1px solid #e8ebf0; box-shadow:0 2px 8px rgba(0,0,0,.03); }
    .header h1 { margin:0; font-size:24px; color:#111827; }
    .header p { margin:8px 0 0; color:#6b7280; font-size:14px; }
    .toolbar { padding:12px 18px; background:#fff; border-bottom:1px solid #e8ebf0; display:flex; gap:10px; align-items:center; flex-wrap:wrap; }
    .toolbar input { padding:9px 12px; border:1px solid #d1d5db; border-radius:10px; font-size:14px; min-width:220px; }
    .toolbar button { padding:9px 13px; border:0; border-radius:10px; background:#eef2ff; color:#3730a3; cursor:pointer; font-size:14px; }
    .toolbar button:hover { background:#e0e7ff; }
    .status { font-size:13px; color:#6b7280; margin-left:auto; }
    .chat-box { flex:1; overflow-y:auto; padding:24px; }
    .message { margin-bottom:18px; display:flex; }
    .message.user { justify-content:flex-end; }
    .bubble { max-width:76%; padding:14px 16px; border-radius:16px; white-space:pre-wrap; line-height:1.6; font-size:15px; }
    .user .bubble { background:#2563eb; color:#fff; border-bottom-right-radius:4px; }
    .assistant .bubble { background:#fff; color:#111827; border:1px solid #e5e7eb; border-bottom-left-radius:4px; }
    .meta { margin-top:8px; font-size:12px; color:#6b7280; }
    .quick-area { padding:10px 16px; background:#fff; border-top:1px solid #f0f2f5; display:flex; gap:8px; flex-wrap:wrap; }
    .quick-btn { padding:8px 10px; border-radius:999px; border:1px solid #dbeafe; background:#eff6ff; color:#1d4ed8; cursor:pointer; font-size:13px; }
    .quick-btn:hover { background:#dbeafe; }
    .input-area { padding:16px; background:#fff; border-top:1px solid #e8ebf0; display:flex; gap:10px; }
    textarea { flex:1; height:54px; resize:none; border:1px solid #d1d5db; border-radius:14px; padding:12px 14px; font-size:15px; line-height:1.5; outline:none; }
    textarea:focus { border-color:#2563eb; box-shadow:0 0 0 3px rgba(37,99,235,.12); }
    .send-btn { width:96px; border:0; border-radius:14px; background:#2563eb; color:white; font-size:16px; cursor:pointer; }
    .send-btn:hover { background:#1d4ed8; }
    .send-btn:disabled { background:#9ca3af; cursor:not-allowed; }
  </style>
</head>
<body>
<div class="container">
  <div class="header">
    <h1>智能电商客服 Agent 系统</h1>
    <p>Qwen LoRA 意图路由 + RAG 政策问答 + Function Calling 工具调用 + Redis/FSM 多轮退货流程</p>
  </div>

  <div class="toolbar">
    <span>Session ID：</span>
    <input id="sessionId" value="web001" />
    <button onclick="resetSession()">重置会话</button>
    <button onclick="checkHealth()">检查服务</button>
    <button onclick="checkSession()">查看状态</button>
    <span class="status" id="statusText">Ready</span>
  </div>

  <div class="chat-box" id="chatBox"></div>

  <div class="quick-area">
    <button class="quick-btn" onclick="quickSend('我签收商品 3 天了，不想要了，可以退货吗？')">售后政策</button>
    <button class="quick-btn" onclick="quickSend('帮我查一下订单 OD20250001，手机号 13800000001')">订单查询</button>
    <button class="quick-btn" onclick="quickSend('我要退货')">发起退货</button>
    <button class="quick-btn" onclick="quickSend('OD20250001，13800000001')">订单+手机号</button>
    <button class="quick-btn" onclick="quickSend('不想要了')">退货原因</button>
    <button class="quick-btn" onclick="quickSend('123456')">验证码 123456</button>
    <button class="quick-btn" onclick="quickSend('确认退货')">确认退货</button>
    <button class="quick-btn" onclick="quickSend('我要转人工')">转人工</button>
  </div>

  <div class="input-area">
    <textarea id="messageInput" placeholder="请输入问题，例如：我要退货 / 帮我查订单 OD20250001，手机号 13800000001"></textarea>
    <button class="send-btn" id="sendBtn" onclick="sendMessage()">发送</button>
  </div>
</div>

<script>
const chatBox = document.getElementById("chatBox");
const messageInput = document.getElementById("messageInput");
const sendBtn = document.getElementById("sendBtn");
const statusText = document.getElementById("statusText");

function addMessage(role, content, meta) {
  const wrapper = document.createElement("div");
  wrapper.className = "message " + role;
  const bubble = document.createElement("div");
  bubble.className = "bubble";
  bubble.textContent = content;
  if (meta) {
    const m = document.createElement("div");
    m.className = "meta";
    m.textContent = meta;
    bubble.appendChild(m);
  }
  wrapper.appendChild(bubble);
  chatBox.appendChild(wrapper);
  chatBox.scrollTop = chatBox.scrollHeight;
}

async function sendMessage() {
  const sessionId = document.getElementById("sessionId").value.trim() || "web001";
  const message = messageInput.value.trim();
  if (!message) return;

  addMessage("user", message);
  messageInput.value = "";
  sendBtn.disabled = true;
  statusText.textContent = "处理中...";

  try {
    const resp = await fetch("/chat", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({session_id: sessionId, message})
    });

    const data = await resp.json();
    if (!resp.ok) {
      addMessage("assistant", "请求失败：" + JSON.stringify(data, null, 2));
      return;
    }

    const meta = data.intent ? `intent=${data.intent}, router=${data.router}` : "";
    addMessage("assistant", data.answer, meta);
  } catch (err) {
    addMessage("assistant", "请求异常：" + err);
  } finally {
    sendBtn.disabled = false;
    statusText.textContent = "Ready";
    messageInput.focus();
  }
}

function quickSend(text) {
  messageInput.value = text;
  sendMessage();
}

async function resetSession() {
  const sessionId = document.getElementById("sessionId").value.trim() || "web001";
  await fetch("/session/" + encodeURIComponent(sessionId), {method:"DELETE"});
  addMessage("assistant", "当前会话已重置：" + sessionId);
}

async function checkHealth() {
  const resp = await fetch("/health");
  const data = await resp.json();
  addMessage("assistant", "服务状态：" + JSON.stringify(data, null, 2));
}

async function checkSession() {
  const sessionId = document.getElementById("sessionId").value.trim() || "web001";
  const resp = await fetch("/session/" + encodeURIComponent(sessionId));
  const data = await resp.json();
  addMessage("assistant", "当前会话状态：" + JSON.stringify(data, null, 2));
}

messageInput.addEventListener("keydown", function(e) {
  if (e.key === "Enter" && !e.shiftKey) {
    e.preventDefault();
    sendMessage();
  }
});

addMessage("assistant", "你好，我是智能电商客服 Agent。你可以测试：售后政策、订单查询、退货流程、转人工。");
</script>
</body>
</html>
        """
    )
