#!/usr/bin/env python3
"""
测试重排序功能的脚本
"""

import sys
import os
sys.path.append(os.path.dirname(__file__))

from rag_system import Reranker
import logging

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_reranker():
    """测试重排序器"""
    try:
        logger.info("开始测试重排序器...")
        
        # 初始化重排序器
        reranker = Reranker()
        
        # 准备测试数据
        query = "机器学习基础概念"
        documents = [
            {
                'text': '机器学习是人工智能的一个分支，它使计算机能够从数据中学习而无需明确编程。',
                'score': 0.8,
                'metadata': {'file_name': 'test1.txt'}
            },
            {
                'text': '深度学习是机器学习的一个子集，使用神经网络来模拟人脑的工作方式。',
                'score': 0.7,
                'metadata': {'file_name': 'test2.txt'}
            },
            {
                'text': '今天天气很好，适合出门散步。',
                'score': 0.3,
                'metadata': {'file_name': 'test3.txt'}
            }
        ]
        
        logger.info(f"测试查询: {query}")
        logger.info(f"测试文档数量: {len(documents)}")
        
        # 执行重排序
        result = reranker.rerank(query, documents, top_k=2)
        
        logger.info("重排序完成")
        logger.info(f"返回结果数量: {len(result)}")
        
        for i, doc in enumerate(result):
            logger.info(f"排名 {i+1}: 文件={doc['metadata']['file_name']}, "
                       f"原始分数={doc['score']}, 重排序分数={doc.get('rerank_score', 'N/A')}")
        
        return True
        
    except Exception as e:
        logger.error(f"重排序测试失败: {e}")
        return False

if __name__ == "__main__":
    success = test_reranker()
    if success:
        print("✅ 重排序测试成功")
    else:
        print("❌ 重排序测试失败")
        sys.exit(1)
