# 首先设置环境
import config_env
config_env.setup_environment()

import os
import json
import numpy as np
import faiss
from typing import List, Dict, Any
from sentence_transformers import SentenceTransformer
from FlagEmbedding import FlagReranker
import PyPDF2
from docx import Document
import pandas as pd
import markdown
import logging

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ModelScope支持
try:
    from modelscope import snapshot_download
    MODELSCOPE_AVAILABLE = True
    logger.info("ModelScope已安装，将使用ModelScope下载模型")
except ImportError:
    MODELSCOPE_AVAILABLE = False
    logger.warning("ModelScope未安装，将使用Hugging Face下载模型")

# DeepSeek API支持
try:
    from openai import OpenAI
    DEEPSEEK_AVAILABLE = True
    logger.info("DeepSeek API支持已启用")
except ImportError:
    DEEPSEEK_AVAILABLE = False
    logger.warning("OpenAI库未安装，DeepSeek API不可用")

class DocumentProcessor:
    """文档处理器，支持多种格式的文档解析"""
    
    def __init__(self):
        self.supported_formats = ['.pdf', '.docx', '.xlsx', '.md', '.txt']
    
    def process_pdf(self, file_path: str) -> str:
        """处理PDF文件"""
        text = ""
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
        except Exception as e:
            logger.error(f"处理PDF文件错误: {e}")
        return text
    
    def process_docx(self, file_path: str) -> str:
        """处理DOCX文件"""
        text = ""
        try:
            doc = Document(file_path)
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
        except Exception as e:
            logger.error(f"处理DOCX文件错误: {e}")
        return text
    
    def process_xlsx(self, file_path: str) -> str:
        """处理XLSX文件"""
        text = ""
        try:
            df = pd.read_excel(file_path)
            text = df.to_string(index=False)
        except Exception as e:
            logger.error(f"处理XLSX文件错误: {e}")
        return text
    
    def process_markdown(self, file_path: str) -> str:
        """处理Markdown文件"""
        text = ""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                content = file.read()
                # 保留原始markdown内容，也可以选择转换为纯文本
                text = content
        except Exception as e:
            logger.error(f"处理Markdown文件错误: {e}")
        return text
    
    def process_txt(self, file_path: str) -> str:
        """处理TXT文件"""
        text = ""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                text = file.read()
        except Exception as e:
            logger.error(f"处理TXT文件错误: {e}")
        return text
    
    def process_file(self, file_path: str) -> str:
        """根据文件扩展名处理文件"""
        _, ext = os.path.splitext(file_path)
        ext = ext.lower()
        
        if ext == '.pdf':
            return self.process_pdf(file_path)
        elif ext == '.docx':
            return self.process_docx(file_path)
        elif ext in ['.xlsx', '.xls']:
            return self.process_xlsx(file_path)
        elif ext == '.md':
            return self.process_markdown(file_path)
        elif ext == '.txt':
            return self.process_txt(file_path)
        else:
            logger.warning(f"不支持的文件格式: {ext}")
            return ""
    
    def chunk_text(self, text: str, chunk_size: int = 500, overlap: int = 50) -> List[str]:
        """将文本分块"""
        if not text.strip():
            return []
        
        chunks = []
        start = 0
        text_length = len(text)
        
        while start < text_length:
            end = start + chunk_size
            if end > text_length:
                end = text_length
            
            chunk = text[start:end]
            chunks.append(chunk.strip())
            
            if end == text_length:
                break
                
            start += chunk_size - overlap
        
        return [chunk for chunk in chunks if chunk.strip()]

def download_model_with_modelscope(model_name: str) -> str:
    """使用ModelScope下载模型，返回本地路径"""
    if not MODELSCOPE_AVAILABLE:
        logger.warning("ModelScope不可用，返回原始模型名称")
        return model_name
    
    try:
        # 对于BGE模型，我们直接使用原始的Hugging Face名称
        # ModelScope会自动尝试从镜像源下载
        logger.info(f"尝试通过ModelScope下载模型: {model_name}")
        
        # 设置ModelScope环境变量以使用镜像
        import os
        os.environ['MODELSCOPE_CACHE'] = os.path.expanduser('~/.cache/modelscope')
        
        # 直接使用snapshot_download，让ModelScope处理模型路径
        model_dir = snapshot_download(model_name, cache_dir=os.environ.get('MODELSCOPE_CACHE'))
        logger.info(f"ModelScope下载成功: {model_dir}")
        return model_dir
        
    except Exception as e:
        logger.warning(f"ModelScope下载失败: {e}")
        logger.info("回退到Hugging Face下载")
        return model_name

class VectorStore:
    """向量存储器，使用FAISS进行向量存储和检索"""
    
    def __init__(self, embedding_model_name: str = "BAAI/bge-large-zh-v1.5"):
        # 尝试使用ModelScope下载模型
        model_path = download_model_with_modelscope(embedding_model_name)
        self.embedding_model = SentenceTransformer(model_path)
        self.dimension = self.embedding_model.get_sentence_embedding_dimension()
        self.index = None
        self.documents = []
        self.metadata = []
        
    def create_embeddings(self, texts: List[str]) -> np.ndarray:
        """创建文本向量"""
        embeddings = self.embedding_model.encode(texts, normalize_embeddings=True)
        return embeddings
    
    def build_index(self, documents: List[str], metadata: List[Dict[str, Any]]):
        """构建FAISS索引"""
        self.documents = documents
        self.metadata = metadata
        
        if not documents:
            logger.warning("没有文档可以构建索引")
            return
        
        embeddings = self.create_embeddings(documents)
        
        # 创建FAISS索引
        self.index = faiss.IndexFlatIP(self.dimension)  # 使用内积相似度
        self.index.add(embeddings.astype('float32'))
        
        logger.info(f"成功构建索引，包含 {len(documents)} 个文档块")
    
    def search(self, query: str, top_k: int = 10) -> List[Dict[str, Any]]:
        """搜索相关文档"""
        if self.index is None or len(self.documents) == 0:
            logger.warning("索引未构建或为空")
            return []
        
        query_embedding = self.create_embeddings([query])
        scores, indices = self.index.search(query_embedding.astype('float32'), top_k)
        
        results = []
        for i, (score, idx) in enumerate(zip(scores[0], indices[0])):
            if idx < len(self.documents):
                results.append({
                    'text': self.documents[idx],
                    'score': float(score),
                    'metadata': self.metadata[idx] if idx < len(self.metadata) else {},
                    'rank': i + 1
                })
        
        return results
    
    def save_index(self, save_path: str):
        """保存索引到文件"""
        os.makedirs(save_path, exist_ok=True)
        
        if self.index is not None:
            # 保存FAISS索引
            faiss.write_index(self.index, os.path.join(save_path, "faiss_index"))
            
            # 保存文档和元数据
            with open(os.path.join(save_path, "documents.json"), 'w', encoding='utf-8') as f:
                json.dump({
                    'documents': self.documents,
                    'metadata': self.metadata
                }, f, ensure_ascii=False, indent=2)
            
            logger.info(f"索引已保存到: {save_path}")
    
    def load_index(self, load_path: str):
        """从文件加载索引"""
        try:
            # 加载FAISS索引
            index_path = os.path.join(load_path, "faiss_index")
            if os.path.exists(index_path):
                self.index = faiss.read_index(index_path)
                
                # 加载文档和元数据
                docs_path = os.path.join(load_path, "documents.json")
                if os.path.exists(docs_path):
                    with open(docs_path, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                        self.documents = data.get('documents', [])
                        self.metadata = data.get('metadata', [])
                
                logger.info(f"成功加载索引，包含 {len(self.documents)} 个文档块")
                return True
        except Exception as e:
            logger.error(f"加载索引失败: {e}")
        
        return False

class Reranker:
    """重排序器"""
    
    def __init__(self, model_name: str = "BAAI/bge-reranker-large"):
        try:
            # 尝试使用ModelScope下载模型
            model_path = download_model_with_modelscope(model_name)
            
            # 添加更多的初始化参数以避免分段错误
            self.reranker = FlagReranker(
                model_path, 
                use_fp16=False,  # 禁用fp16可能避免一些内存问题
                batch_size=1,    # 使用较小的批量大小
                max_length=512   # 限制最大长度
            )
            self.model_loaded = True
            logger.info(f"重排序模型加载成功: {model_path}")
        except Exception as e:
            logger.error(f"重排序模型加载失败: {e}")
            self.reranker = None
            self.model_loaded = False
    
    def rerank(self, query: str, documents: List[Dict[str, Any]], top_k: int = 5) -> List[Dict[str, Any]]:
        """重新排序文档"""
        if not documents:
            logger.warning("重排序: 没有文档可以重排序")
            return []
        
        if not self.model_loaded or self.reranker is None:
            logger.warning("重排序模型未加载，跳过重排序步骤")
            # 如果重排序模型未加载，直接返回按原始分数排序的结果
            return sorted(documents, key=lambda x: x.get('score', 0), reverse=True)[:top_k]
        
        try:
            # 限制文档数量以避免内存问题
            max_docs = min(len(documents), 20)  # 最多处理20个文档
            limited_docs = documents[:max_docs]
            
            # 准备重排序的文档对，并限制文本长度
            pairs = []
            for doc in limited_docs:
                text = doc['text']
                # 截断过长的文本以避免内存问题
                if len(text) > 500:
                    text = text[:500] + "..."
                pairs.append([query[:200], text])  # 同时限制查询长度
            
            logger.info(f"开始重排序 {len(pairs)} 个文档对")
            
            # 分批处理以避免内存问题
            batch_size = 5
            all_scores = []
            
            for i in range(0, len(pairs), batch_size):
                batch_pairs = pairs[i:i + batch_size]
                try:
                    batch_scores = self.reranker.compute_score(batch_pairs)
                    if isinstance(batch_scores, (list, tuple)):
                        all_scores.extend(batch_scores)
                    else:
                        all_scores.append(batch_scores)
                except Exception as e:
                    logger.error(f"批次 {i//batch_size + 1} 重排序失败: {e}")
                    # 如果某个批次失败，给这些文档默认分数
                    all_scores.extend([0.0] * len(batch_pairs))
            
            # 确保分数数量与文档数量匹配
            if len(all_scores) != len(limited_docs):
                logger.warning(f"重排序分数数量({len(all_scores)})与文档数量({len(limited_docs)})不匹配")
                # 补充缺失的分数或截断多余的分数
                while len(all_scores) < len(limited_docs):
                    all_scores.append(0.0)
                all_scores = all_scores[:len(limited_docs)]
            
            # 更新分数并重新排序
            for i, score in enumerate(all_scores):
                try:
                    limited_docs[i]['rerank_score'] = float(score)
                except (ValueError, TypeError):
                    limited_docs[i]['rerank_score'] = 0.0
            
            # 按重排序分数降序排列
            reranked_docs = sorted(limited_docs, key=lambda x: x.get('rerank_score', 0), reverse=True)
            
            logger.info(f"重排序完成，返回前 {min(top_k, len(reranked_docs))} 个文档")
            return reranked_docs[:top_k]
            
        except Exception as e:
            logger.error(f"重排序过程中发生错误: {e}")
            logger.info("回退到原始分数排序")
            # 发生错误时，回退到按原始分数排序
            return sorted(documents, key=lambda x: x.get('score', 0), reverse=True)[:top_k]

class DeepSeekLLM:
    """DeepSeek大语言模型接口"""
    
    def __init__(self, api_key: str = None, base_url: str = "https://api.deepseek.com"):
        """
        初始化DeepSeek LLM
        
        Args:
            api_key: DeepSeek API密钥，如果不提供会从环境变量DEEPSEEK_API_KEY读取
            base_url: DeepSeek API基础URL
        """
        if not DEEPSEEK_AVAILABLE:
            logger.warning("DeepSeek API不可用，将使用简单的基于规则的回答")
            self.client = None
            return
        
        os.environ['DEEPSEEK_API_KEY'] = 'sk-5cf1b45edda349c48c84475e382a17b8'
        self.api_key = api_key or os.getenv('DEEPSEEK_API_KEY')
        if not self.api_key:
            logger.warning("未设置DeepSeek API密钥，请设置环境变量DEEPSEEK_API_KEY")
            self.client = None
            return
            
        try:
            self.client = OpenAI(
                api_key=self.api_key,
                base_url=base_url
            )
            logger.info("DeepSeek API客户端初始化成功")
        except Exception as e:
            logger.error(f"DeepSeek API客户端初始化失败: {e}")
            self.client = None
    
    def generate_answer(self, question: str, context: str, max_tokens: int = 2000) -> str:
        """
        使用DeepSeek生成基于上下文的回答
        
        Args:
            question: 用户问题
            context: 检索到的相关文档内容
            max_tokens: 最大生成token数
            
        Returns:
            生成的中文回答
        """
        if not self.client:
            return self._fallback_answer(question, context)
        
        try:
            # 构建prompt
            prompt = self._build_prompt(question, context)
            
            # 调用DeepSeek API
            response = self.client.chat.completions.create(
                model="deepseek-chat",
                messages=[
                    {
                        "role": "system",
                        "content": "你是一个专业的AI助手，擅长根据提供的文档内容回答用户问题。请始终用中文回答，回答要准确、详细且有条理。"
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                max_tokens=max_tokens,
                temperature=0.3,
                stream=False
            )
            
            answer = response.choices[0].message.content.strip()
            logger.info("DeepSeek API调用成功")
            return answer
            
        except Exception as e:
            logger.error(f"DeepSeek API调用失败: {e}")
            return self._fallback_answer(question, context)
    
    def _build_prompt(self, question: str, context: str) -> str:
        """构建发送给DeepSeek的prompt"""
        prompt = f"""请根据以下文档内容回答用户的问题。

**用户问题：**
{question}

**相关文档内容：**
{context}

**回答要求：**
1. 请用中文回答
2. 基于提供的文档内容进行回答
3. 如果文档内容不足以回答问题，请明确说明
4. 回答要结构清晰、逻辑严谨
5. 可以适当总结和归纳文档中的关键信息

**回答：**"""
        
        return prompt
    
    def _fallback_answer(self, question: str, context: str) -> str:
        """当DeepSeek API不可用时的备用回答生成"""
        if not context.strip():
            return "抱歉，我无法在知识库中找到与您问题相关的信息。"
        
        answer = f"根据知识库中的相关文档，针对您的问题「{question}」，我找到了以下相关信息：\n\n"
        answer += f"{context[:1000]}..." if len(context) > 1000 else context
        answer += "\n\n注意：当前使用的是简化回答模式。要获得更智能的回答，请配置DeepSeek API密钥。"
        
        return answer

class RAGSystem:
    """RAG检索增强生成系统"""
    
    def __init__(self):
        self.document_processor = DocumentProcessor()
        self.vector_store = VectorStore()
        self.reranker = Reranker()
        self.deepseek_llm = DeepSeekLLM()
    
    def build_knowledge_base(self, folder_path: str, save_path: str) -> Dict[str, Any]:
        """构建知识库"""
        if not os.path.exists(folder_path):
            return {"success": False, "message": f"文件夹不存在: {folder_path}"}
        
        all_documents = []
        all_metadata = []
        processed_files = 0
        
        # 遍历文件夹中的所有文件
        for root, dirs, files in os.walk(folder_path):
            for file in files:
                file_path = os.path.join(root, file)
                _, ext = os.path.splitext(file)
                
                if ext.lower() in self.document_processor.supported_formats:
                    try:
                        # 处理文档
                        text = self.document_processor.process_file(file_path)
                        if text.strip():
                            # 分块
                            chunks = self.document_processor.chunk_text(text)
                            
                            # 添加到文档列表
                            for i, chunk in enumerate(chunks):
                                all_documents.append(chunk)
                                all_metadata.append({
                                    'file_path': file_path,
                                    'file_name': file,
                                    'chunk_id': i,
                                    'total_chunks': len(chunks)
                                })
                            
                            processed_files += 1
                            logger.info(f"已处理文件: {file}, 生成 {len(chunks)} 个文本块")
                    
                    except Exception as e:
                        logger.error(f"处理文件 {file} 时出错: {e}")
        
        if not all_documents:
            return {"success": False, "message": "未找到可处理的文档"}
        
        # 构建向量索引
        self.vector_store.build_index(all_documents, all_metadata)
        
        # 保存索引
        faiss_save_path = os.path.join(save_path, "faiss")
        self.vector_store.save_index(faiss_save_path)
        
        return {
            "success": True,
            "message": f"成功构建知识库，处理了 {processed_files} 个文件，生成 {len(all_documents)} 个文本块",
            "processed_files": processed_files,
            "total_chunks": len(all_documents)
        }
    
    def load_knowledge_base(self, faiss_path: str) -> bool:
        """加载知识库"""
        return self.vector_store.load_index(faiss_path)
    
    def query(self, question: str, faiss_path: str, top_k: int = 10, rerank_top_k: int = 5) -> Dict[str, Any]:
        """查询知识库"""
        # 加载知识库（如果尚未加载）
        if self.vector_store.index is None:
            if not self.load_knowledge_base(faiss_path):
                logger.error("无法加载知识库，请先生成向量知识库")
                return {
                    "success": False,
                    "message": "无法加载知识库，请先生成向量知识库"
                }
        
        try:
            # 向量检索
            logger.info(f"开始查询知识库，问题: {question}, top_k: {top_k}, rerank_top_k: {rerank_top_k}")
            logger.info("正在进行向量检索...")
            if not question.strip():
                logger.warning("查询问题为空，无法进行检索")
                return {
                    "success": False,
                    "message": "查询问题不能为空"
                }
            search_results = self.vector_store.search(question, top_k)
            
            if not search_results:
                logger.info("未找到相关文档")
                return {
                    "success": False,
                    "message": "未找到相关文档"
                }
            logger.info(f"检索到 {len(search_results)} 个相关文档")
            # 按分数排序
            search_results = sorted(search_results, key=lambda x: x['score'], reverse=True)
            
            logger.info("正在进行重排序...")
            if rerank_top_k <= 0:
                rerank_top_k = 5
            
            # 重排序（包含错误处理）
            try:
                if hasattr(self.reranker, 'model_loaded') and not self.reranker.model_loaded:
                    logger.warning("重排序模型未加载，跳过重排序步骤")
                    reranked_results = search_results[:rerank_top_k]
                else:
                    reranked_results = self.reranker.rerank(question, search_results, rerank_top_k)
                    if not reranked_results:
                        logger.warning("重排序返回空结果，使用原始检索结果")
                        reranked_results = search_results[:rerank_top_k]
            except Exception as rerank_error:
                logger.error(f"重排序失败: {rerank_error}")
                logger.info("使用原始检索结果代替重排序结果")
                reranked_results = search_results[:rerank_top_k]
            
            if not reranked_results:
                logger.info("没有找到相关文档")
                return {
                    "success": False,
                    "message": "没有找到相关文档"
                }
            
            # 使用DeepSeek LLM生成智能回答
            context = "\n\n".join([doc['text'] for doc in reranked_results])

            print(f"context: {context[:100]}...")  # 打印前100个字符以检查内容
            
            # 使用DeepSeek生成回答
            answer = self.deepseek_llm.generate_answer(question, context)
            
            return {
                "success": True,
                "answer": answer,
                "context": context,
                "relevant_docs": reranked_results[:3],  # 返回前3个最相关的文档
                "total_retrieved": len(search_results)
            }
        
        except Exception as e:
            logger.error(f"查询过程中出错: {e}")
            return {
                "success": False,
                "message": f"查询失败: {str(e)}"
            }
