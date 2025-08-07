#!/usr/bin/env python
# run.py
"""
启动脚本，用于启动天气查询应用
"""

import os
import sys

# 确保能够正确导入项目模块
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

# 导入并运行主程序
from main import main

if __name__ == "__main__":
    main()