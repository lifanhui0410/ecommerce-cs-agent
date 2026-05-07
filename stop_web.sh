#!/bin/zsh

echo "停止 9001 / 8000 服务..."

if lsof -ti:9001 >/dev/null 2>&1; then
  kill -9 $(lsof -ti:9001) >/dev/null 2>&1 || true
fi

if lsof -ti:8000 >/dev/null 2>&1; then
  kill -9 $(lsof -ti:8000) >/dev/null 2>&1 || true
fi

echo "FastAPI 服务已停止。"
echo "Redis 默认保留运行。如需停止 Redis：docker compose down"
