#!/usr/bin/env python3
"""
环境配置脚本 - 设置必要的环境变量和警告抑制
"""

import os
import warnings
import multiprocessing

def setup_environment():
    """设置环境变量和警告抑制"""
    
    # 设置ModelScope缓存目录
    os.environ['MODELSCOPE_CACHE'] = os.path.expanduser('~/.cache/modelscope')
    os.environ['HF_ENDPOINT'] = 'https://hf-mirror.com'
    
    # 抑制各种警告
    os.environ['PYTHONWARNINGS'] = 'ignore::UserWarning:multiprocessing.resource_tracker,ignore::UserWarning'
    os.environ['PYTHONDONTWRITEBYTECODE'] = '1'
    
    # 设置多进程启动方法（可能有助于避免资源泄漏）
    try:
        multiprocessing.set_start_method('spawn', force=True)
    except RuntimeError:
        pass  # 如果已经设置过，忽略错误
    
    # 抑制特定的警告类型
    warnings.filterwarnings('ignore', category=UserWarning, module='multiprocessing.resource_tracker')
    warnings.filterwarnings('ignore', category=UserWarning, module='transformers')
    warnings.filterwarnings('ignore', category=FutureWarning)
    
    # 创建必要的目录
    cache_dir = os.environ['MODELSCOPE_CACHE']
    os.makedirs(cache_dir, exist_ok=True)
    
    print("✅ 环境配置完成")

if __name__ == "__main__":
    setup_environment()
