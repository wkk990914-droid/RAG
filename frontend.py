# 首先设置环境
import config_env
config_env.setup_environment()

import gradio as gr
import requests
import os
import json
import logging
from typing import Tuple, Optional

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# FastAPI后端配置
BACKEND_URL = "http://localhost:8000"

class RAGInterface:
    """RAG系统的Gradio界面"""
    
    def __init__(self):
        self.current_faiss_path = None
    
    def build_knowledge_base(self, folder_path: str, save_path: str) -> Tuple[str, str]:
        """构建知识库的接口函数"""
        try:
            # 验证输入
            if not folder_path or not folder_path.strip():
                return "❌ 错误：请输入文件夹路径", ""
            
            if not save_path or not save_path.strip():
                return "❌ 错误：请输入保存路径", ""
            
            if not os.path.exists(folder_path):
                return f"❌ 错误：文件夹不存在: {folder_path}", ""
            
            # 发送请求到后端
            response = requests.post(
                f"{BACKEND_URL}/build_knowledge_base",
                json={
                    "folder_path": folder_path,
                    "save_path": save_path
                },
                timeout=300  # 5分钟超时
            )
            
            if response.status_code == 200:
                result = response.json()
                self.current_faiss_path = os.path.join(save_path, "faiss")
                success_msg = f"✅ {result['message']}"
                faiss_path = self.current_faiss_path
                return success_msg, faiss_path
            else:
                error_msg = f"❌ 构建失败: {response.json().get('detail', '未知错误')}"
                return error_msg, ""
        
        except requests.exceptions.ConnectionError:
            return "❌ 错误：无法连接到后端服务，请确保后端服务正在运行", ""
        except requests.exceptions.Timeout:
            return "❌ 错误：请求超时，构建知识库可能需要较长时间", ""
        except Exception as e:
            logger.error(f"构建知识库时发生错误: {str(e)}")
            return f"❌ 构建失败: {str(e)}", ""
    
    def query_knowledge_base(self, question: str, faiss_path: str, top_k: int, rerank_top_k: int) -> str:
        """查询知识库的接口函数"""
        try:
            # 验证输入
            if not question or not question.strip():
                return "❌ 请输入您的问题"
            
            if not faiss_path or not faiss_path.strip():
                return "❌ 请先生成向量知识库或指定FAISS路径"
            
            if not os.path.exists(faiss_path):
                return f"❌ FAISS索引路径不存在: {faiss_path}"
            
            # 发送查询请求到后端
            response = requests.post(
                f"{BACKEND_URL}/query",
                json={
                    "question": question,
                    "faiss_path": faiss_path,
                    "top_k": top_k,
                    "rerank_top_k": rerank_top_k
                },
                timeout=60  # 1分钟超时
            )
            
            if response.status_code == 200:
                result = response.json()
                if result["success"]:
                    answer = result["answer"]
                    total_retrieved = result.get("total_retrieved", 0)
                    return f"📚 检索到 {total_retrieved} 个相关文档\n\n{answer}"
                else:
                    return f"❌ 查询失败: {result.get('message', '未知错误')}"
            else:
                error_detail = response.json().get('detail', '未知错误')
                return f"❌ 查询失败: {error_detail}"
        
        except requests.exceptions.ConnectionError:
            return "❌ 错误：无法连接到后端服务，请确保后端服务正在运行"
        except requests.exceptions.Timeout:
            return "❌ 错误：查询超时"
        except Exception as e:
            logger.error(f"查询知识库时发生错误: {str(e)}")
            return f"❌ 查询失败: {str(e)}"
    
    def check_backend_status(self) -> str:
        """检查后端服务状态"""
        try:
            response = requests.get(f"{BACKEND_URL}/health", timeout=5)
            if response.status_code == 200:
                return "✅ 后端服务运行正常"
            else:
                return "❌ 后端服务异常"
        except:
            return "❌ 无法连接到后端服务"
    
    def get_supported_formats(self) -> str:
        """获取支持的文件格式"""
        try:
            response = requests.get(f"{BACKEND_URL}/supported_formats", timeout=5)
            if response.status_code == 200:
                result = response.json()
                formats = ", ".join(result["supported_formats"])
                return f"📄 支持的文件格式: {formats}\n{result['description']}"
            else:
                return "❌ 无法获取支持的文件格式"
        except:
            return "📄 支持的文件格式: .pdf, .docx, .xlsx, .md, .txt"

def create_interface():
    """创建Gradio界面"""
    rag_interface = RAGInterface()
    
    with gr.Blocks(title="RAG知识库问答系统", theme=gr.themes.Soft()) as interface:
        gr.Markdown(
            """
            # 🧠 RAG知识库问答系统
            
            这是一个基于检索增强生成(RAG)的智能问答系统，支持多种文档格式的知识库构建和中文问答。
            """
        )
        
        # 服务状态检查
        with gr.Row():
            status_btn = gr.Button("🔍 检查后端服务状态", variant="secondary")
            status_output = gr.Textbox(label="服务状态", interactive=False)
        
        # 支持的文件格式信息
        with gr.Row():
            formats_btn = gr.Button("📄 查看支持的文件格式", variant="secondary")
            formats_output = gr.Textbox(label="支持的文件格式", interactive=False)
        
        gr.Markdown("---")
        
        # 知识库构建部分
        with gr.Tab("🏗️ 构建知识库"):
            gr.Markdown(
                """
                ### 步骤1：构建向量知识库
                
                请指定包含文档的文件夹路径和保存向量数据的路径。系统将自动处理文件夹中的所有支持格式的文档。
                """
            )
            
            with gr.Row():
                with gr.Column():
                    folder_input = gr.Textbox(
                        label="📁 文档文件夹路径",
                        placeholder="例如: /path/to/your/documents",
                        info="包含PDF、DOCX、XLSX、Markdown、TXT文件的文件夹"
                    )
                    save_input = gr.Textbox(
                        label="💾 保存路径",
                        placeholder="例如: /path/to/save/vector_db",
                        info="向量数据库保存的路径"
                    )
                    build_btn = gr.Button("🚀 生成向量知识库", variant="primary", size="lg")
                
                with gr.Column():
                    build_output = gr.Textbox(
                        label="构建结果",
                        lines=5,
                        interactive=False
                    )
                    faiss_path_output = gr.Textbox(
                        label="FAISS路径",
                        interactive=False,
                        info="生成的向量数据库路径，用于后续查询"
                    )
        
        gr.Markdown("---")
        
        # 问答部分
        with gr.Tab("💬 智能问答"):
            gr.Markdown(
                """
                ### 步骤2：智能问答
                
                基于构建的知识库进行智能问答。系统会使用BGE模型进行向量检索，然后使用重排序模型优化结果，最后生成中文回答。
                """
            )
            
            with gr.Row():
                with gr.Column():
                    question_input = gr.Textbox(
                        label="❓ 您的问题",
                        placeholder="请输入您想要询问的问题...",
                        lines=3
                    )
                    
                    faiss_path_input = gr.Textbox(
                        label="📊 FAISS路径",
                        placeholder="向量数据库路径 (自动填充或手动输入)",
                        info="使用上面生成的FAISS路径或手动指定"
                    )
                    
                    with gr.Row():
                        top_k_slider = gr.Slider(
                            minimum=1,
                            maximum=20,
                            value=10,
                            step=1,
                            label="🔍 检索数量 (top_k)",
                            info="从向量数据库检索的文档数量"
                        )
                        
                        rerank_k_slider = gr.Slider(
                            minimum=1,
                            maximum=10,
                            value=5,
                            step=1,
                            label="🎯 重排序数量 (rerank_top_k)",
                            info="重排序后保留的文档数量"
                        )
                    
                    query_btn = gr.Button("🤖 提问", variant="primary", size="lg")
                
                with gr.Column():
                    answer_output = gr.Textbox(
                        label="🤖 智能回答",
                        lines=15,
                        interactive=False,
                        show_copy_button=True
                    )
        
        # 事件绑定
        status_btn.click(
            fn=rag_interface.check_backend_status,
            outputs=status_output
        )
        
        formats_btn.click(
            fn=rag_interface.get_supported_formats,
            outputs=formats_output
        )
        
        build_btn.click(
            fn=rag_interface.build_knowledge_base,
            inputs=[folder_input, save_input],
            outputs=[build_output, faiss_path_output]
        )
        
        # 当FAISS路径生成后，自动填充到查询界面
        faiss_path_output.change(
            fn=lambda x: x,
            inputs=faiss_path_output,
            outputs=faiss_path_input
        )
        
        query_btn.click(
            fn=rag_interface.query_knowledge_base,
            inputs=[question_input, faiss_path_input, top_k_slider, rerank_k_slider],
            outputs=answer_output
        )
        
        # 示例和说明
        gr.Markdown(
            """
            ---
            
            ### 📚 使用说明
            
            1. **构建知识库**：
               - 准备包含文档的文件夹（支持PDF、DOCX、XLSX、Markdown、TXT格式）
               - 指定保存向量数据的路径
               - 点击"生成向量知识库"按钮
            
            2. **智能问答**：
               - 在问题框中输入您的问题
               - 确保FAISS路径正确（通常会自动填充）
               - 调整检索和重排序参数（可选）
               - 点击"提问"按钮获取答案
            
            3. **技术特性**：
               - 使用BGE模型进行文档向量化
               - FAISS向量数据库进行高效检索
               - 重排序模型优化检索结果
               - 支持中文问答，无论文档语言
            
            ### ⚠️ 注意事项
            
            - 首次使用时会下载模型，请确保网络连接稳定
            - 构建知识库需要一定时间，请耐心等待
            - 确保后端服务正在运行（python backend.py）
            """
        )
    
    return interface

if __name__ == "__main__":
    # 创建并启动界面
    interface = create_interface()
    interface.launch(
        server_name="0.0.0.0",
        server_port=7860,
        share=False,
        debug=True
    )
