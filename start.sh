#!/bin/bash
# 星鉴 (Star Appraisal) - 启动脚本
# 启动后端 (FastAPI) 和前端 (Vite Dev Server)

set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

echo "⭐ 星鉴 - 个人工作台"
echo "===================="
echo ""

# 1. 启动后端
echo "🔧 启动后端服务 (FastAPI :8000)..."
cd "$SCRIPT_DIR/backend"
source venv/bin/activate
python run.py &
BACKEND_PID=$!
sleep 2

# 检查后端是否启动成功
if curl -s http://localhost:8000/api/health > /dev/null 2>&1; then
    echo "✅ 后端服务已启动: http://localhost:8000"
    echo "   API 文档: http://localhost:8000/docs"
else
    echo "❌ 后端启动失败"
    exit 1
fi

# 2. 启动前端
echo ""
echo "🔧 启动前端开发服务器 (Vite :5173)..."
cd "$SCRIPT_DIR/frontend"
npx vite --host 0.0.0.0 --port 5173 &
FRONTEND_PID=$!
sleep 2

echo ""
echo "===================="
echo "⭐ 星鉴已就绪！"
echo "   前端: http://localhost:5173"
echo "   后端: http://localhost:8000"
echo ""
echo "按 Ctrl+C 停止所有服务"
echo "===================="

# 等待任一进程退出
trap "kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; exit 0" SIGINT SIGTERM
wait
