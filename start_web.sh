#!/bin/zsh

cd "$(dirname "$0")"

PYTHON="${PYTHON:-/opt/anaconda3/envs/ecommerce-agent/bin/python}"

if [ ! -x "$PYTHON" ]; then
  echo "找不到 Python 环境：$PYTHON"
  echo "请确认 Conda 环境 ecommerce-agent 是否存在。"
  exit 1
fi

mkdir -p logs

echo "启动 Redis..."
docker compose up -d

echo "清理旧的 9001 / 8000 服务..."
if lsof -ti:9001 >/dev/null 2>&1; then
  kill -9 $(lsof -ti:9001) >/dev/null 2>&1 || true
fi

if lsof -ti:8000 >/dev/null 2>&1; then
  kill -9 $(lsof -ti:8000) >/dev/null 2>&1 || true
fi

echo "启动订单服务：http://localhost:9001/docs"
$PYTHON -m uvicorn mock_services.order_service:app --host 0.0.0.0 --port 9001 > logs/order_service.log 2>&1 &

echo "启动主服务：http://localhost:8000/docs"
$PYTHON -m uvicorn app.main:app --host 0.0.0.0 --port 8000 > logs/main_service.log 2>&1 &

echo "等待服务启动..."
for i in {1..30}; do
  if curl -s http://localhost:8000/health >/dev/null 2>&1; then
    echo "主服务已启动。"
    break
  fi
  sleep 1
done

echo ""
echo "演示入口："
echo "- Web UI: http://localhost:8000/ui"
echo "- API Docs: http://localhost:8000/docs"
echo "- Order Docs: http://localhost:9001/docs"
echo ""
echo "测试数据："
echo "- 订单号：OD20250001"
echo "- 手机号：13800000001"
echo "- 固定验证码：123456"
echo ""
echo "日志文件："
echo "- logs/order_service.log"
echo "- logs/main_service.log"
echo ""
echo "打开网页..."
open http://localhost:8000/ui
