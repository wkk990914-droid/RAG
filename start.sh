#!/bin/bash

# RAG知识库系统启动脚本

echo "🚀 正在启动RAG知识库系统..."

# 检查是否安装了必要的包
echo "📦 检查依赖包..."
python -c "import fastapi, gradio, sentence_transformers, faiss" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "❌ 缺少必要的依赖包，正在安装..."
    pip install -r requirements.txt
    if [ $? -ne 0 ]; then
        echo "❌ 依赖包安装失败，请手动运行: pip install -r requirements.txt"
        exit 1
    fi
fi

echo "✅ 依赖包检查完成"

# 设置ModelScope环境变量
echo "🔧 配置ModelScope环境..."
export MODELSCOPE_CACHE="$HOME/.cache/modelscope"
export HF_ENDPOINT="https://hf-mirror.com"
# 抑制多进程警告和资源跟踪器警告
export PYTHONWARNINGS="ignore::UserWarning:multiprocessing.resource_tracker,ignore::UserWarning"
export PYTHONDONTWRITEBYTECODE=1
mkdir -p "$MODELSCOPE_CACHE"
echo "✅ ModelScope环境配置完成"

# 创建日志目录
mkdir -p logs

# 启动后端服务
echo "🔧 启动后端服务..."
PYTHONWARNINGS="ignore::UserWarning:multiprocessing.resource_tracker,ignore::UserWarning" python backend.py > logs/backend.log 2>&1 &
BACKEND_PID=$!
echo "🔧 后端服务PID: $BACKEND_PID"

# 等待后端服务启动
echo "⏳ 等待后端服务启动..."
sleep 15

# 检查后端服务是否正常
curl -s http://localhost:8000/health > /dev/null
if [ $? -eq 0 ]; then
    echo "✅ 后端服务启动成功"
else
    echo "❌ 后端服务启动失败，请检查日志: logs/backend.log"
    kill $BACKEND_PID 2>/dev/null
    exit 1
fi

# 启动前端服务
echo "🎨 启动前端服务..."
PYTHONWARNINGS="ignore::UserWarning:multiprocessing.resource_tracker,ignore::UserWarning" python frontend.py > logs/frontend.log 2>&1 &
FRONTEND_PID=$!
echo "🎨 前端服务PID: $FRONTEND_PID"

echo ""
echo "🎉 RAG知识库系统启动完成！"
echo ""
echo "📍 访问地址:"
echo "   前端界面: http://localhost:7860"
echo "   后端API:  http://localhost:8000"
echo ""
echo "📋 服务信息:"
echo "   后端PID: $BACKEND_PID"
echo "   前端PID: $FRONTEND_PID"
echo ""
echo "📄 日志文件:"
echo "   后端日志: logs/backend.log"
echo "   前端日志: logs/frontend.log"
echo ""
echo "🛑 停止服务: 按 Ctrl+C 或运行 ./stop.sh"
echo ""

# 保存PID到文件，方便停止
echo $BACKEND_PID > logs/backend.pid
echo $FRONTEND_PID > logs/frontend.pid

# 等待用户中断
trap "echo '🛑 正在停止服务...'; kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; echo '✅ 服务已停止'; exit 0" INT

# 保持脚本运行
while true; do
    sleep 1
done
