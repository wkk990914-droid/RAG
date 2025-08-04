#!/usr/bin/env python3
"""
ModelScope模型下载脚本
用于预先下载模型，避免首次运行时等待
"""

import os
import sys
import logging
from pathlib import Path

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def install_modelscope():
    """安装ModelScope"""
    try:
        import modelscope
        logger.info("ModelScope已安装")
        return True
    except ImportError:
        logger.info("正在安装ModelScope...")
        import subprocess
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "modelscope"])
            logger.info("ModelScope安装成功")
            return True
        except subprocess.CalledProcessError as e:
            logger.error(f"ModelScope安装失败: {e}")
            return False

def download_models():
    """下载所需的模型"""
    
    if not install_modelscope():
        logger.error("无法安装ModelScope，退出")
        return False
    
    try:
        from modelscope import snapshot_download
    except ImportError:
        logger.error("无法导入ModelScope，请手动安装: pip install modelscope")
        return False
    
    # 定义要下载的模型 - 直接使用Hugging Face名称，让ModelScope处理镜像
    models = {
        "BGE嵌入模型": "BAAI/bge-large-zh-v1.5",
        "BGE重排序模型": "BAAI/bge-reranker-large"
    }
    
    success_count = 0
    
    # 设置ModelScope缓存目录
    import os
    os.environ['MODELSCOPE_CACHE'] = os.path.expanduser('~/.cache/modelscope')
    
    for model_desc, model_name in models.items():
        try:
            logger.info(f"开始下载 {model_desc}: {model_name}")
            
            # 使用ModelScope下载，会自动尝试镜像源
            cache_dir = snapshot_download(
                model_name, 
                cache_dir=os.environ.get('MODELSCOPE_CACHE')
            )
            
            logger.info(f"✅ {model_desc} 下载完成")
            logger.info(f"   模型路径: {cache_dir}")
            success_count += 1
            
        except Exception as e:
            logger.error(f"❌ {model_desc} 下载失败: {e}")
            logger.info("提示: 如果ModelScope下载失败，系统会自动回退到Hugging Face")
    
    logger.info(f"\n下载完成！成功下载 {success_count}/{len(models)} 个模型")
    
    if success_count == len(models):
        logger.info("🎉 所有模型下载成功！现在可以运行RAG系统了")
        return True
    else:
        logger.warning("⚠️ 部分模型下载失败，系统可能会回退到Hugging Face")
        return False

def check_models():
    """检查模型是否已下载"""
    try:
        import os
        
        # 检查常见的模型缓存位置
        cache_locations = [
            os.path.expanduser('~/.cache/modelscope'),
            os.path.expanduser('~/.cache/huggingface'),
            os.path.expanduser('~/.cache/transformers')
        ]
        
        models = [
            "BAAI/bge-large-zh-v1.5",
            "BAAI/bge-reranker-large"
        ]
        
        logger.info("检查本地模型缓存...")
        
        for cache_dir in cache_locations:
            if os.path.exists(cache_dir):
                logger.info(f"📁 发现缓存目录: {cache_dir}")
                
                # 列出缓存目录中的内容
                try:
                    cached_items = os.listdir(cache_dir)
                    for model_name in models:
                        model_found = False
                        for item in cached_items:
                            if any(part in item.lower() for part in ['bge', 'large', 'zh', 'reranker']):
                                logger.info(f"✅ 可能找到 {model_name} 相关缓存: {item}")
                                model_found = True
                                break
                        if not model_found:
                            logger.info(f"❌ 未找到 {model_name} 缓存")
                except PermissionError:
                    logger.info(f"❓ 无法访问缓存目录: {cache_dir}")
            else:
                logger.info(f"📁 缓存目录不存在: {cache_dir}")
                
    except Exception as e:
        logger.error(f"检查模型缓存时出错: {e}")

def main():
    """主函数"""
    print("🚀 ModelScope模型下载工具")
    print("=" * 50)
    
    if len(sys.argv) > 1 and sys.argv[1] == "check":
        check_models()
        return
    
    print("这个脚本将下载RAG系统所需的模型文件。")
    print("使用ModelScope可以提供更快的下载速度（特别是在中国大陆）。")
    print()
    
    # 显示即将下载的模型
    print("📋 将要下载的模型:")
    print("  1. BGE嵌入模型 (AI-ModelScope/bge-large-zh-v1.5)")
    print("  2. BGE重排序模型 (AI-ModelScope/bge-reranker-large)")
    print()
    
    # 询问用户确认
    try:
        confirm = input("是否继续下载？(y/N): ").strip().lower()
        if confirm not in ['y', 'yes', '是']:
            print("下载已取消")
            return
    except KeyboardInterrupt:
        print("\n下载已取消")
        return
    
    # 开始下载
    print("\n开始下载模型...")
    success = download_models()
    
    if success:
        print("\n🎉 模型下载完成！")
        print("现在可以运行 './start.sh' 启动RAG系统")
    else:
        print("\n⚠️ 模型下载未完全成功")
        print("系统仍可运行，但可能会使用Hugging Face下载模型")

if __name__ == "__main__":
    main()
