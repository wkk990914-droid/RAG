#!/bin/bash

# RAG知识库系统停止脚本

echo "🛑 正在停止RAG知识库系统..."

# 检查PID文件是否存在
if [ -f logs/backend.pid ]; then
    BACKEND_PID=$(cat logs/backend.pid)
    if kill -0 $BACKEND_PID 2>/dev/null; then
        echo "🔧 停止后端服务 (PID: $BACKEND_PID)"
        kill $BACKEND_PID
        sleep 2
        # 强制杀死如果还在运行
        if kill -0 $BACKEND_PID 2>/dev/null; then
            kill -9 $BACKEND_PID
        fi
    fi
    rm -f logs/backend.pid
fi

if [ -f logs/frontend.pid ]; then
    FRONTEND_PID=$(cat logs/frontend.pid)
    if kill -0 $FRONTEND_PID 2>/dev/null; then
        echo "🎨 停止前端服务 (PID: $FRONTEND_PID)"
        kill $FRONTEND_PID
        sleep 2
        # 强制杀死如果还在运行
        if kill -0 $FRONTEND_PID 2>/dev/null; then
            kill -9 $FRONTEND_PID
        fi
    fi
    rm -f logs/frontend.pid
fi

# 额外检查端口占用
echo "🔍 检查端口占用..."
lsof -ti:8000 | xargs kill -9 2>/dev/null || true
lsof -ti:7860 | xargs kill -9 2>/dev/null || true

echo "✅ RAG知识库系统已停止"
