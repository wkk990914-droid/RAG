#!/usr/bin/env python3
"""
RAG系统测试脚本
用于测试各个组件的功能
"""

import os
import sys
import json
import tempfile
import shutil
from pathlib import Path

def create_test_documents():
    """创建测试文档"""
    test_dir = tempfile.mkdtemp(prefix="rag_test_")
    print(f"📁 创建测试文档目录: {test_dir}")
    
    # 创建测试文档
    test_files = {
        "test.txt": "这是一个测试文本文档。\n包含一些中文内容用于测试RAG系统的功能。\n文档处理和向量化功能测试。",
        "test.md": """# 测试Markdown文档

## 介绍
这是一个用于测试的Markdown文档。

## 功能
- 支持中文处理
- 向量化测试
- RAG检索测试

## 结论
系统应该能够正确处理这个文档。
""",
        "test_data.txt": """机器学习是人工智能的一个分支。
深度学习是机器学习的一个子领域。
自然语言处理用于理解和生成人类语言。
向量检索是现代搜索系统的核心技术。
BGE模型在中文文本向量化方面表现优秀。
FAISS是Facebook开发的高效向量相似度搜索库。
"""
    }
    
    for filename, content in test_files.items():
        file_path = os.path.join(test_dir, filename)
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
    
    print(f"✅ 创建了 {len(test_files)} 个测试文档")
    return test_dir

def test_document_processor():
    """测试文档处理器"""
    print("\n🧪 测试文档处理器...")
    
    try:
        from rag_system import DocumentProcessor
        
        processor = DocumentProcessor()
        test_dir = create_test_documents()
        
        # 测试各种文件格式
        for filename in os.listdir(test_dir):
            file_path = os.path.join(test_dir, filename)
            print(f"  📄 处理文件: {filename}")
            
            text = processor.process_file(file_path)
            if text.strip():
                print(f"    ✅ 成功提取文本 ({len(text)} 字符)")
                
                # 测试分块
                chunks = processor.chunk_text(text)
                print(f"    📦 生成了 {len(chunks)} 个文本块")
            else:
                print(f"    ❌ 未能提取文本")
        
        # 清理测试目录
        shutil.rmtree(test_dir)
        print("✅ 文档处理器测试完成")
        
    except ImportError as e:
        print(f"❌ 导入错误: {e}")
        print("请确保已安装所有依赖包: pip install -r requirements.txt")
    except Exception as e:
        print(f"❌ 测试失败: {e}")

def test_vector_store():
    """测试向量存储"""
    print("\n🧪 测试向量存储...")
    
    try:
        from rag_system import VectorStore
        
        # 创建测试文档
        test_documents = [
            "机器学习是人工智能的一个重要分支",
            "深度学习使用神经网络来学习数据模式",
            "自然语言处理帮助计算机理解人类语言",
            "向量检索是现代搜索引擎的核心技术",
            "BGE模型在中文文本表示方面效果很好"
        ]
        
        metadata = [{"id": i, "source": f"doc_{i}"} for i in range(len(test_documents))]
        
        print("  🔧 初始化向量存储...")
        vector_store = VectorStore()
        
        print("  📊 构建索引...")
        vector_store.build_index(test_documents, metadata)
        
        print("  🔍 测试检索...")
        query = "什么是机器学习"
        results = vector_store.search(query, top_k=3)
        
        print(f"  📝 查询: {query}")
        print(f"  📋 检索到 {len(results)} 个结果:")
        for i, result in enumerate(results):
            print(f"    {i+1}. 分数: {result['score']:.3f}")
            print(f"       文本: {result['text'][:50]}...")
        
        # 测试保存和加载
        test_save_path = tempfile.mkdtemp(prefix="rag_index_")
        print(f"  💾 测试保存索引到: {test_save_path}")
        vector_store.save_index(test_save_path)
        
        # 测试加载
        new_vector_store = VectorStore()
        print("  📂 测试加载索引...")
        success = new_vector_store.load_index(test_save_path)
        
        if success:
            print("  ✅ 索引加载成功")
            # 再次测试检索
            results2 = new_vector_store.search(query, top_k=3)
            print(f"  🔍 加载后检索到 {len(results2)} 个结果")
        else:
            print("  ❌ 索引加载失败")
        
        # 清理
        shutil.rmtree(test_save_path)
        print("✅ 向量存储测试完成")
        
    except ImportError as e:
        print(f"❌ 导入错误: {e}")
        print("请确保已安装所有依赖包")
    except Exception as e:
        print(f"❌ 测试失败: {e}")

def test_rag_system():
    """测试完整RAG系统"""
    print("\n🧪 测试完整RAG系统...")
    
    try:
        from rag_system import RAGSystem
        
        # 创建测试文档目录
        test_dir = create_test_documents()
        save_dir = tempfile.mkdtemp(prefix="rag_save_")
        
        print("  🔧 初始化RAG系统...")
        rag = RAGSystem()
        
        print("  🏗️ 构建知识库...")
        result = rag.build_knowledge_base(test_dir, save_dir)
        
        if result["success"]:
            print(f"  ✅ {result['message']}")
            
            # 测试查询
            faiss_path = os.path.join(save_dir, "faiss")
            test_questions = [
                "什么是机器学习？",
                "BGE模型有什么特点？",
                "FAISS是什么？",
                "深度学习和机器学习的关系？"
            ]
            
            print("  💬 测试问答...")
            for question in test_questions:
                print(f"\n    ❓ 问题: {question}")
                answer_result = rag.query(question, faiss_path)
                
                if answer_result["success"]:
                    print(f"    ✅ 检索到 {answer_result.get('total_retrieved', 0)} 个文档")
                    print(f"    🤖 回答: {answer_result['answer'][:100]}...")
                else:
                    print(f"    ❌ 查询失败: {answer_result['message']}")
        else:
            print(f"  ❌ 构建知识库失败: {result['message']}")
        
        # 清理
        shutil.rmtree(test_dir)
        shutil.rmtree(save_dir)
        print("✅ RAG系统测试完成")
        
    except ImportError as e:
        print(f"❌ 导入错误: {e}")
    except Exception as e:
        print(f"❌ 测试失败: {e}")

def test_backend_api():
    """测试后端API"""
    print("\n🧪 测试后端API...")
    
    try:
        import requests
        import time
        
        base_url = "http://localhost:8000"
        
        # 检查服务是否运行
        try:
            response = requests.get(f"{base_url}/health", timeout=5)
            if response.status_code == 200:
                print("  ✅ 后端服务正在运行")
            else:
                print("  ❌ 后端服务异常")
                return
        except requests.exceptions.ConnectionError:
            print("  ❌ 无法连接到后端服务")
            print("  请先启动后端服务: python backend.py")
            return
        
        # 测试支持的格式接口
        print("  📄 测试支持的文件格式接口...")
        response = requests.get(f"{base_url}/supported_formats")
        if response.status_code == 200:
            formats = response.json()
            print(f"    ✅ 支持的格式: {formats['supported_formats']}")
        else:
            print("    ❌ 获取支持格式失败")
        
        print("✅ 后端API测试完成")
        
    except ImportError:
        print("❌ 缺少requests库，请安装: pip install requests")
    except Exception as e:
        print(f"❌ 测试失败: {e}")

def main():
    """主测试函数"""
    print("🚀 开始RAG系统功能测试")
    print("=" * 50)
    
    # 检查Python版本
    if sys.version_info < (3, 8):
        print("❌ 需要Python 3.8或更高版本")
        sys.exit(1)
    
    # 测试各个组件
    test_document_processor()
    test_vector_store()
    test_rag_system()
    test_backend_api()
    
    print("\n" + "=" * 50)
    print("🎉 RAG系统功能测试完成")
    
    print("\n📋 测试总结:")
    print("1. 如果所有测试都通过，系统应该可以正常使用")
    print("2. 如果有测试失败，请检查错误信息并安装缺失的依赖")
    print("3. 首次运行可能需要下载模型，请确保网络连接正常")

if __name__ == "__main__":
    main()
