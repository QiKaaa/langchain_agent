# config/settings.py
import os
from dotenv import load_dotenv

# 加载.env文件中的环境变量
load_dotenv()

# API密钥配置
API_KEYS = {
    "DEEPSEEK": os.getenv("DEEPSEEK_API_KEY"),
}

# 工具类别配置
TOOL_CATEGORIES = ["default", "search", "math"]  # 根据您的需求自定义
