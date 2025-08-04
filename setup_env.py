#!/usr/bin/env python3
"""
设置ModelScope环境的脚本
"""

import os

def setup_modelscope_env():
    """设置ModelScope环境变量"""
    
    # 设置ModelScope使用国内镜像
    os.environ['MODELSCOPE_CACHE'] = os.path.expanduser('~/.cache/modelscope')
    
    # 设置Hugging Face镜像（如果需要）
    # 这些环境变量会让transformers和sentence-transformers使用国内镜像
    mirror_endpoints = [
        'https://hf-mirror.com',
        'https://huggingface.co'  # 备用
    ]
    
    # 设置HF_ENDPOINT用于ModelScope
    os.environ['HF_ENDPOINT'] = mirror_endpoints[0]
    
    print("✅ ModelScope环境配置完成")
    print(f"   ModelScope缓存目录: {os.environ['MODELSCOPE_CACHE']}")
    print(f"   Hugging Face端点: {os.environ['HF_ENDPOINT']}")

if __name__ == "__main__":
    setup_modelscope_env()
