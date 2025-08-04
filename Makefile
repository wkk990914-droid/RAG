# Makefile for RAG Knowledge Base System

.PHONY: help install download-models start stop test clean dev

# Default target
help:
	@echo "RAG知识库系统 - 可用命令:"
	@echo ""
	@echo "  make install        - 安装依赖包"
	@echo "  make download-models - 下载模型文件（使用ModelScope）"
	@echo "  make start          - 启动系统"
	@echo "  make stop           - 停止系统"
	@echo "  make test           - 运行测试"
	@echo "  make clean          - 清理缓存和日志"
	@echo "  make dev            - 开发模式（重新安装并启动）"
	@echo ""

# Install dependencies
install:
	@echo "📦 安装依赖包..."
	pip install -r requirements.txt
	@echo "✅ 依赖包安装完成"

# Download models using ModelScope
download-models:
	@echo "📥 下载模型文件..."
	chmod +x download_models.py
	python download_models.py
	@echo "✅ 模型下载完成"

# Start the system
start:
	@echo "🚀 启动RAG知识库系统..."
	chmod +x start.sh
	./start.sh

# Stop the system
stop:
	@echo "🛑 停止RAG知识库系统..."
	chmod +x stop.sh
	./stop.sh

# Run tests
test:
	@echo "🧪 运行系统测试..."
	chmod +x test_system.py
	python test_system.py

# Clean cache and logs
clean:
	@echo "🧹 清理缓存和日志..."
	rm -rf logs/
	rm -rf __pycache__/
	rm -rf *.pyc
	rm -rf .pytest_cache/
	@echo "✅ 清理完成"

# Development mode
dev: clean install
	@echo "🔧 开发模式启动..."
	make start

# Create test environment
test-env:
	@echo "🧪 创建测试环境..."
	mkdir -p test_documents
	echo "这是一个测试文档。" > test_documents/test1.txt
	echo "# 测试Markdown\n\n这是测试内容。" > test_documents/test2.md
	@echo "✅ 测试环境创建完成，文档位于 test_documents/"

# Install in development mode
install-dev: install
	@echo "🔧 安装开发依赖..."
	pip install pytest black flake8 mypy
	@echo "✅ 开发依赖安装完成"

# Format code
format:
	@echo "🎨 格式化代码..."
	black *.py
	@echo "✅ 代码格式化完成"

# Lint code
lint:
	@echo "🔍 代码检查..."
	flake8 *.py
	@echo "✅ 代码检查完成"

# Type check
typecheck:
	@echo "🔍 类型检查..."
	mypy *.py
	@echo "✅ 类型检查完成"

# Check system requirements
check:
	@echo "🔍 检查系统要求..."
	@python --version
	@pip --version
	@echo "✅ 系统要求检查完成"
