# RAG知识库问答系统

这是一个基于FastAPI后端和Gradio前端的RAG（检索增强生成）知识库问答系统。支持多种文档格式，使用BGE embedding进行向量化，FAISS进行向量存储和检索，并支持中文问答。

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 启动系统

使用启动脚本（推荐）：
```bash
chmod +x start.sh stop.sh
./start.sh
```

或者手动启动：
```bash
# 启动后端服务
python backend.py

# 在另一个终端启动前端服务
python frontend.py
```

### 3. 预下载模型（推荐）

使用ModelScope预下载模型（中国大陆用户推荐）：
```bash
python download_models.py
```

### 4. 访问系统

- 前端界面: http://localhost:7860
- 后端API: http://localhost:8000
- API文档: http://localhost:8000/docs

### 5. 停止系统

```bash
./stop.sh
```

## 📋 功能特性

### 模型下载优化
- **ModelScope支持**: 为中国大陆用户提供更快的模型下载速度
- **智能镜像**: 自动使用HF-Mirror等国内镜像源
- **自动回退**: 如果ModelScope不可用，自动使用Hugging Face
- **预下载选项**: 可提前下载模型，避免首次运行等待
- **环境优化**: 自动配置最优的下载环境

### 支持的文档格式
- PDF文件 (.pdf)
- Word文档 (.docx)
- Excel表格 (.xlsx)
- Markdown文件 (.md)
- 纯文本文件 (.txt)

### 技术特性
- **向量化模型**: BGE (BAAI/bge-large-zh-v1.5)
- **向量数据库**: FAISS
- **重排序模型**: BGE Reranker (BAAI/bge-reranker-large)
- **文档处理**: 自动分块，支持多种格式
- **中文回答**: 无论文档语言，统一使用中文回答

## 🔧 使用方法

### 1. 构建知识库

1. 准备文档文件夹，包含需要处理的文档
2. 在界面中输入文档文件夹路径
3. 指定向量数据库保存路径
4. 点击"生成向量知识库"按钮
5. 等待处理完成

### 2. 智能问答

1. 在问题框中输入您的问题
2. 确保FAISS路径正确（通常会自动填充）
3. 调整检索参数（可选）：
   - **检索数量 (top_k)**: 从向量数据库检索的文档数量（默认10）
   - **重排序数量 (rerank_top_k)**: 重排序后保留的文档数量（默认5）
4. 点击"提问"按钮获取答案

## 📁 项目结构

```
read_paper/
├── requirements.txt          # 依赖包列表
├── rag_system.py            # RAG系统核心逻辑
├── backend.py               # FastAPI后端服务
├── frontend.py              # Gradio前端界面
├── start.sh                 # 启动脚本
├── stop.sh                  # 停止脚本
├── README.md                # 项目说明文档
└── logs/                    # 日志目录
    ├── backend.log          # 后端日志
    ├── frontend.log         # 前端日志
    ├── backend.pid          # 后端进程ID
    └── frontend.pid         # 前端进程ID
```

## 🛠️ API接口

### 构建知识库
```http
POST /build_knowledge_base
Content-Type: application/json

{
    "folder_path": "/path/to/documents",
    "save_path": "/path/to/save/vector_db"
}
```

### 查询知识库
```http
POST /query
Content-Type: application/json

{
    "question": "您的问题",
    "faiss_path": "/path/to/faiss/index",
    "top_k": 10,
    "rerank_top_k": 5
}
```

### 健康检查
```http
GET /health
```

### 支持的文件格式
```http
GET /supported_formats
```

## ⚙️ 配置说明

### 环境变量
- `BACKEND_URL`: 后端服务地址（默认: http://localhost:8000）

### 模型配置
- **向量化模型**: BAAI/bge-large-zh-v1.5
- **重排序模型**: BAAI/bge-reranker-large

> 首次运行时会自动下载模型，请确保网络连接稳定。

### 文档处理配置
- **分块大小**: 500字符
- **重叠大小**: 50字符

## 📝 注意事项

1. **模型下载**: 首次使用时会自动下载模型文件，需要一定时间和网络带宽
2. **内存需求**: 建议至少8GB内存，处理大量文档时可能需要更多内存
3. **处理时间**: 构建知识库的时间取决于文档数量和大小
4. **文件编码**: 文本文件需要是UTF-8编码
5. **路径格式**: 建议使用绝对路径，避免相对路径问题

## 🐛 故障排除

### 常见问题

1. **无法连接到后端服务**
   - 检查后端服务是否正常启动
   - 查看 `logs/backend.log` 日志文件

2. **模型下载失败**
   - 检查网络连接
   - 尝试使用代理或镜像源

3. **文档处理失败**
   - 检查文档格式是否支持
   - 确认文件路径正确
   - 查看日志文件了解具体错误

4. **内存不足**
   - 减少批处理大小
   - 使用较小的模型
   - 增加系统内存

### 日志查看

```bash
# 查看后端日志
tail -f logs/backend.log

# 查看前端日志
tail -f logs/frontend.log
```

## 🤝 贡献

欢迎提交Issue和Pull Request来改进这个项目。

## 📄 许可证

MIT License

## 🙏 致谢

- [BGE](https://github.com/FlagOpen/FlagEmbedding) - 向量化和重排序模型
- [FAISS](https://github.com/facebookresearch/faiss) - 向量相似度搜索
- [FastAPI](https://fastapi.tiangolo.com/) - 后端框架
- [Gradio](https://gradio.app/) - 前端界面框架
