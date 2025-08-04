# 项目概览

## 📁 文件结构

```
read_paper/
├── requirements.txt          # Python依赖包列表
├── config.json              # 系统配置文件
├── .env.example             # 环境变量示例文件
├── Makefile                 # 构建和管理脚本
├── README.md                # 详细项目文档
├── QUICKSTART.md            # 快速开始指南
├── 
├── rag_system.py            # RAG系统核心逻辑
├── backend.py               # FastAPI后端服务
├── frontend.py              # Gradio前端界面
├── 
├── start.sh                 # 系统启动脚本
├── stop.sh                  # 系统停止脚本
├── test_system.py           # 系统功能测试脚本
└── logs/                    # 日志目录（运行时创建）
    ├── backend.log          # 后端服务日志
    ├── frontend.log         # 前端服务日志
    ├── backend.pid          # 后端进程ID
    └── frontend.pid         # 前端进程ID
```

## 🧩 系统架构

### 核心组件

1. **DocumentProcessor** - 文档处理器
   - 支持PDF、DOCX、XLSX、Markdown、TXT格式
   - 自动文本提取和分块处理

2. **VectorStore** - 向量存储器
   - 使用BGE模型进行文本向量化
   - FAISS索引构建和检索
   - 向量数据持久化存储

3. **Reranker** - 重排序器
   - 使用BGE Reranker模型
   - 优化检索结果排序

4. **RAGSystem** - 完整的RAG系统
   - 集成所有组件
   - 提供统一的API接口

### 服务架构

```
┌─────────────────┐    HTTP API    ┌─────────────────┐
│   Gradio前端     │  ◄───────────► │   FastAPI后端    │
│   (frontend.py) │                │   (backend.py)  │
└─────────────────┘                └─────────────────┘
                                           │
                                           ▼
                                   ┌─────────────────┐
                                   │   RAG系统核心    │
                                   │  (rag_system.py)│
                                   └─────────────────┘
                                           │
                        ┌─────────────────────────────────────┐
                        ▼                  ▼                  ▼
                ┌─────────────┐    ┌─────────────┐    ┌─────────────┐
                │ 文档处理器   │    │ 向量存储器   │    │ 重排序器    │
                │DocumentProc │    │VectorStore  │    │ Reranker    │
                └─────────────┘    └─────────────┘    └─────────────┘
```

## 🔄 工作流程

### 1. 知识库构建流程

```
文档文件夹 → 文档解析 → 文本分块 → 向量化 → FAISS索引 → 保存到磁盘
     │           │          │         │          │           │
     │           │          │         │          │           └─ 持久化存储
     │           │          │         │          └─ 相似度搜索索引
     │           │          │         └─ BGE embedding
     │           │          └─ 文本chunking
     │           └─ 多格式文档处理
     └─ PDF/DOCX/XLSX/MD/TXT
```

### 2. 问答检索流程

```
用户问题 → 向量化 → FAISS检索 → 重排序 → 答案生成 → 中文回答
    │         │         │         │         │         │
    │         │         │         │         │         └─ 中文回答模板
    │         │         │         │         └─ 基于上下文生成
    │         │         │         └─ BGE Reranker
    │         │         └─ 相似度检索 (top_k)
    │         └─ BGE embedding
    └─ 自然语言问题
```

## 🛠️ 技术栈

### 后端技术
- **FastAPI**: 现代、快速的Web框架
- **Pydantic**: 数据验证和序列化
- **Uvicorn**: ASGI服务器

### 前端技术
- **Gradio**: 快速构建ML应用界面
- **Requests**: HTTP客户端库

### 机器学习
- **Sentence Transformers**: 句子向量化
- **FlagEmbedding**: BGE模型封装
- **FAISS**: 向量相似度搜索
- **PyTorch**: 深度学习框架

### 文档处理
- **PyPDF2**: PDF文件处理
- **python-docx**: Word文档处理
- **openpyxl**: Excel文件处理
- **pandas**: 数据处理

## 🎯 核心特性

### 1. 多格式文档支持
- PDF文档自动文本提取
- Word文档段落提取
- Excel表格数据转换
- Markdown文本保留
- 纯文本文件处理

### 2. 智能文本处理
- 自动文本分块（chunk_size=500, overlap=50）
- 保留文档元数据信息
- 支持大文件处理

### 3. 高效向量检索
- BGE大规模中文向量模型
- FAISS高性能相似度搜索
- 可配置的检索参数

### 4. 智能重排序
- BGE Reranker模型优化
- 提高检索结果质量
- 可调节的重排序数量

### 5. 中文问答优化
- 基于规则的中文回答生成
- 支持多种问题类型识别
- 保持回答的一致性和准确性

## 🔧 配置选项

### 模型配置
- `embedding_model`: 向量化模型（默认: BAAI/bge-large-zh-v1.5）
- `reranker_model`: 重排序模型（默认: BAAI/bge-reranker-large）

### 文本处理配置
- `chunk_size`: 文本块大小（默认: 500）
- `chunk_overlap`: 重叠大小（默认: 50）

### 检索配置
- `max_results`: 最大检索结果数（默认: 10）
- `rerank_top_k`: 重排序保留数（默认: 5）

### 服务配置
- `backend_port`: 后端端口（默认: 8000）
- `frontend_port`: 前端端口（默认: 7860）

## 📊 性能优化

### 1. 内存优化
- 批量处理文档
- 向量数据压缩存储
- 及时释放临时变量

### 2. 速度优化
- FAISS索引优化
- 并行文档处理
- 缓存向量结果

### 3. 存储优化
- 压缩向量数据
- 增量索引更新
- 定期清理临时文件

## 🚀 扩展功能

### 可能的改进方向

1. **模型集成**
   - 集成大语言模型（GPT、Claude等）
   - 支持多种embedding模型
   - 自定义reranker模型

2. **功能增强**
   - 多语言支持
   - 图片和表格内容提取
   - 文档相似度分析

3. **用户体验**
   - 搜索历史记录
   - 个性化推荐
   - 实时搜索建议

4. **部署优化**
   - Docker容器化
   - 分布式部署
   - 负载均衡支持
