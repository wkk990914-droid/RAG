#!/usr/bin/env python3
"""
轻量级RAG配置 - 禁用重排序以避免潜在的内存问题
"""

import os
import logging

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_lightweight_rag():
    """创建轻量级RAG系统实例，禁用重排序"""
    from rag_system import RAGSystem, DocumentProcessor, VectorStore, DeepSeekLLM
    
    class LightweightReranker:
        """简化的重排序器，仅按原始分数排序"""
        
        def __init__(self):
            self.model_loaded = False
            logger.info("使用轻量级重排序器（无需模型加载）")
        
        def rerank(self, query, documents, top_k=5):
            """简单按分数排序，不使用重排序模型"""
            if not documents:
                return []
            
            # 按原始分数排序
            sorted_docs = sorted(documents, key=lambda x: x.get('score', 0), reverse=True)
            return sorted_docs[:top_k]
    
    class LightweightRAGSystem(RAGSystem):
        """轻量级RAG系统"""
        
        def __init__(self):
            self.document_processor = DocumentProcessor()
            self.vector_store = VectorStore()
            self.reranker = LightweightReranker()  # 使用轻量级重排序器
            self.deepseek_llm = DeepSeekLLM()
            logger.info("轻量级RAG系统初始化完成")
    
    return LightweightRAGSystem()

if __name__ == "__main__":
    rag = create_lightweight_rag()
    print("✅ 轻量级RAG系统创建成功")
