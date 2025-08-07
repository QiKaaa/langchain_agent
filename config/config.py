# config.py
"""
配置文件，用于存储API密钥和其他配置信息
"""
import os
from dotenv import load_dotenv

# 加载.env文件中的环境变量
load_dotenv()

# API密钥配置
API_KEYS = {
    "DEEPSEEK": os.getenv("DEEPSEEK_API_KEY")  # 请替换为实际的DeepSeek API密钥
}

# 默认工具类别
DEFAULT_TOOL_CATEGORIES = ["weather"]