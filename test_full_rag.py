#!/usr/bin/env python3
"""
完整的RAG系统测试脚本
"""

import sys
import os
import tempfile
import shutil
sys.path.append(os.path.dirname(__file__))

from rag_system import RAGSystem
import logging

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_test_documents():
    """创建测试文档"""
    test_dir = tempfile.mkdtemp()
    
    # 创建测试文件
    with open(os.path.join(test_dir, "test1.txt"), "w", encoding="utf-8") as f:
        f.write("机器学习是人工智能的一个重要分支，它使计算机系统能够自动从数据中学习和改进性能，而无需明确的编程指令。")
    
    with open(os.path.join(test_dir, "test2.txt"), "w", encoding="utf-8") as f:
        f.write("深度学习是机器学习的一个子集，它使用多层神经网络来模拟人脑的工作方式，能够处理复杂的非线性关系。")
    
    return test_dir

def test_full_rag_system():
    """测试完整的RAG系统"""
    test_dir = None
    save_dir = None
    
    try:
        logger.info("开始测试完整RAG系统...")
        
        # 创建测试文档
        test_dir = create_test_documents()
        save_dir = tempfile.mkdtemp()
        
        logger.info(f"测试文档目录: {test_dir}")
        logger.info(f"保存目录: {save_dir}")
        
        # 初始化RAG系统
        rag = RAGSystem()
        
        # 构建知识库
        logger.info("构建知识库...")
        build_result = rag.build_knowledge_base(test_dir, save_dir)
        
        if not build_result["success"]:
            logger.error(f"构建知识库失败: {build_result['message']}")
            return False
        
        logger.info(f"知识库构建成功: {build_result['message']}")
        
        # 查询测试
        faiss_path = os.path.join(save_dir, "faiss")
        query = "什么是机器学习？"
        
        logger.info(f"测试查询: {query}")
        
        # 执行查询
        result = rag.query(query, faiss_path, top_k=5, rerank_top_k=3)
        
        if not result["success"]:
            logger.error(f"查询失败: {result['message']}")
            return False
        
        logger.info("查询成功")
        logger.info(f"回答: {result['answer'][:100]}...")
        logger.info(f"检索到的文档数量: {result['total_retrieved']}")
        logger.info(f"相关文档数量: {len(result['relevant_docs'])}")
        
        return True
        
    except Exception as e:
        logger.error(f"RAG系统测试失败: {e}")
        return False
    
    finally:
        # 清理临时文件
        if test_dir and os.path.exists(test_dir):
            shutil.rmtree(test_dir)
        if save_dir and os.path.exists(save_dir):
            shutil.rmtree(save_dir)

if __name__ == "__main__":
    success = test_full_rag_system()
    if success:
        print("✅ 完整RAG系统测试成功")
    else:
        print("❌ 完整RAG系统测试失败")
        sys.exit(1)
