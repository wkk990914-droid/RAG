# 快速开始指南

## 🚀 系统要求

- Python 3.8+
- 8GB+ 内存（推荐）
- 网络连接（用于下载模型）

## 📦 安装步骤

### 1. 克隆或下载项目

```bash
git clone <repository-url>
cd read_paper
```

### 2. 安装依赖

```bash
# 使用 Makefile（推荐）
make install

# 或者直接使用 pip
pip install -r requirements.txt
```

### 3. 启动系统

```bash
# 使用 Makefile
make start

# 或者使用启动脚本
./start.sh
```

### 4. 预下载模型（推荐）

为了更快的启动速度，建议预先下载模型：

```bash
# 使用 Makefile（推荐）
make download-models

# 或者直接运行脚本
python download_models.py
```

> 💡 **提示**: 使用ModelScope下载模型在中国大陆速度更快

### 5. 访问系统

- 前端界面: http://localhost:7860
- 后端API: http://localhost:8000/docs

## 🔧 基本使用

### 构建知识库

1. 准备文档文件夹（支持 PDF、DOCX、XLSX、MD、TXT）
2. 在前端界面输入文档路径和保存路径
3. 点击"生成向量知识库"
4. 等待处理完成

### 智能问答

1. 输入您的问题
2. 确保FAISS路径正确
3. 调整检索参数（可选）
4. 点击"提问"获取答案

## 🧪 运行测试

```bash
# 运行系统测试
make test

# 或者直接运行
python test_system.py
```

## 🛑 停止系统

```bash
# 使用 Makefile
make stop

# 或者使用停止脚本
./stop.sh
```

## 📋 常用命令

```bash
# 查看帮助
make help

# 清理缓存
make clean

# 开发模式
make dev

# 创建测试环境
make test-env
```

## ⚠️ 注意事项

1. 首次运行会下载模型文件（约2-3GB）
2. 确保有足够的磁盘空间
3. 大量文档处理需要时间，请耐心等待
4. 如遇问题，查看 `logs/` 目录下的日志文件

## 🆘 故障排除

### 模型下载失败
```bash
# 设置代理（如果需要）
export HF_ENDPOINT=https://hf-mirror.com
```

### 内存不足
- 减少文档数量
- 使用较小的模型
- 增加系统内存

### 端口冲突
- 修改 `config.json` 中的端口配置
- 或者停止占用端口的其他服务
