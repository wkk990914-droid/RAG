# 首先设置环境
import config_env
config_env.setup_environment()

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, Dict, Any
import os
import logging
from rag_system import RAGSystem

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 创建FastAPI应用
app = FastAPI(title="RAG Knowledge Base API", version="1.0.0")

# 添加CORS中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 初始化RAG系统
rag_system = RAGSystem()

# 请求模型
class BuildKnowledgeBaseRequest(BaseModel):
    folder_path: str
    save_path: str

class QueryRequest(BaseModel):
    question: str
    faiss_path: str
    top_k: Optional[int] = 10
    rerank_top_k: Optional[int] = 5

# 响应模型
class BuildKnowledgeBaseResponse(BaseModel):
    success: bool
    message: str
    processed_files: Optional[int] = None
    total_chunks: Optional[int] = None

class QueryResponse(BaseModel):
    success: bool
    answer: Optional[str] = None
    message: Optional[str] = None
    total_retrieved: Optional[int] = None

@app.get("/")
async def root():
    """根路径"""
    return {"message": "RAG Knowledge Base API is running"}

@app.get("/health")
async def health_check():
    """健康检查"""
    return {"status": "healthy"}

@app.post("/build_knowledge_base", response_model=BuildKnowledgeBaseResponse)
async def build_knowledge_base(request: BuildKnowledgeBaseRequest):
    """构建知识库"""
    try:
        logger.info(f"开始构建知识库 - 文件夹: {request.folder_path}, 保存路径: {request.save_path}")
        
        # 验证文件夹路径
        if not os.path.exists(request.folder_path):
            raise HTTPException(status_code=400, detail=f"文件夹不存在: {request.folder_path}")
        
        # 构建知识库
        result = rag_system.build_knowledge_base(request.folder_path, request.save_path)
        
        if result["success"]:
            logger.info(f"知识库构建成功: {result['message']}")
            return BuildKnowledgeBaseResponse(**result)
        else:
            logger.error(f"知识库构建失败: {result['message']}")
            raise HTTPException(status_code=400, detail=result["message"])
    
    except Exception as e:
        logger.error(f"构建知识库时发生错误: {str(e)}")
        raise HTTPException(status_code=500, detail=f"内部服务器错误: {str(e)}")

@app.post("/query", response_model=QueryResponse)
async def query_knowledge_base(request: QueryRequest):
    """查询知识库"""
    try:
        logger.info(f"收到查询请求: {request.question}")
        
        # 验证FAISS路径
        if not os.path.exists(request.faiss_path):
            raise HTTPException(status_code=400, detail=f"FAISS索引路径不存在: {request.faiss_path}")
        
        # 查询知识库
        result = rag_system.query(
            question=request.question,
            faiss_path=request.faiss_path,
            top_k=request.top_k,
            rerank_top_k=request.rerank_top_k
        )
        
        if result["success"]:
            logger.info(f"查询成功，检索到 {result.get('total_retrieved', 0)} 个相关文档")
            return QueryResponse(
                success=True,
                answer=result["answer"],
                total_retrieved=result.get("total_retrieved")
            )
        else:
            logger.warning(f"查询失败: {result['message']}")
            return QueryResponse(
                success=False,
                message=result["message"]
            )
    
    except Exception as e:
        logger.error(f"查询知识库时发生错误: {str(e)}")
        raise HTTPException(status_code=500, detail=f"内部服务器错误: {str(e)}")

@app.get("/supported_formats")
async def get_supported_formats():
    """获取支持的文件格式"""
    return {
        "supported_formats": [".pdf", ".docx", ".xlsx", ".md", ".txt"],
        "description": "支持PDF、Word文档、Excel表格、Markdown和纯文本文件"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
