"""
pytest配置文件
"""
import sys
from pathlib import Path

# 将backend目录添加到Python路径
backend_dir = Path(__file__).parent.parent
sys.path.insert(0, str(backend_dir))
