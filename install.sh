#!/bin/bash

# RAG知识库系统完整安装脚本

echo "🚀 RAG知识库系统安装程序"
echo "========================="
echo ""

# 检查Python版本
echo "🔍 检查Python版本..."
python_version=$(python3 --version 2>&1)
if [[ $? -eq 0 ]]; then
    echo "✅ Python版本: $python_version"
else
    echo "❌ Python3未安装或不在PATH中"
    exit 1
fi

# 检查pip
echo "🔍 检查pip..."
pip_version=$(python3 -m pip --version 2>&1)
if [[ $? -eq 0 ]]; then
    echo "✅ pip版本: $pip_version"
else
    echo "❌ pip未安装"
    exit 1
fi

echo ""
echo "📦 步骤1: 安装Python依赖包"
echo "-------------------------"

# 安装依赖包
python3 -m pip install -r requirements.txt
if [[ $? -eq 0 ]]; then
    echo "✅ 依赖包安装成功"
else
    echo "❌ 依赖包安装失败"
    exit 1
fi

echo ""
echo "📥 步骤2: 下载模型文件"
echo "---------------------"

# 询问是否下载模型
echo "是否使用ModelScope预下载模型？"
echo "  - 推荐中国大陆用户选择 Y（更快的下载速度）"
echo "  - 其他地区用户可选择 N（首次启动时自动下载）"
echo ""
read -p "预下载模型？(Y/n): " download_choice

if [[ $download_choice =~ ^[Yy]$ ]] || [[ -z $download_choice ]]; then
    echo "开始下载模型..."
    python3 download_models.py
    if [[ $? -eq 0 ]]; then
        echo "✅ 模型下载完成"
    else
        echo "⚠️ 模型下载未完全成功，系统仍可正常运行"
    fi
else
    echo "⏭️ 跳过模型预下载，首次运行时将自动下载"
fi

echo ""
echo "🔧 步骤3: 设置执行权限"
echo "-------------------"

# 设置脚本执行权限
chmod +x start.sh stop.sh test_system.py download_models.py
echo "✅ 执行权限设置完成"

echo ""
echo "🧪 步骤4: 运行系统测试（可选）"
echo "----------------------------"

read -p "是否运行系统测试？(y/N): " test_choice
if [[ $test_choice =~ ^[Yy]$ ]]; then
    echo "运行系统测试..."
    python3 test_system.py
else
    echo "⏭️ 跳过系统测试"
fi

echo ""
echo "🎉 安装完成！"
echo "============"
echo ""
echo "📋 下一步操作："
echo "  1. 启动系统：./start.sh 或 make start"
echo "  2. 访问前端：http://localhost:7860"
echo "  3. 访问API：http://localhost:8000/docs"
echo "  4. 停止系统：./stop.sh 或 make stop"
echo ""
echo "📚 更多信息："
echo "  - 详细文档：README.md"
echo "  - 快速开始：QUICKSTART.md"
echo "  - 系统架构：ARCHITECTURE.md"
echo ""
echo "🆘 如需帮助："
echo "  - 查看日志：tail -f logs/backend.log"
echo "  - 运行测试：python3 test_system.py"
echo "  - 检查模型：python3 download_models.py check"
echo ""

# 询问是否立即启动
read -p "是否立即启动系统？(y/N): " start_choice
if [[ $start_choice =~ ^[Yy]$ ]]; then
    echo ""
    echo "🚀 启动系统..."
    ./start.sh
else
    echo ""
    echo "✨ 安装完成！运行 './start.sh' 来启动系统"
fi
