#!/usr/bin/env python
"""
确保日志目录存在
"""
import os
from pathlib import Path

# 创建必要的目录
directories = [
    "logs",
    "temp"
]

for dir_name in directories:
    dir_path = Path(dir_name)
    dir_path.mkdir(exist_ok=True)
    print(f"确保目录存在: {dir_path}")

print("所有必要的目录已准备就绪！")