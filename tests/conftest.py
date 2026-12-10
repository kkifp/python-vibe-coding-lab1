"""pytest 公共 fixture 占位。测试用例将在后续小步补充。"""
import sys
from pathlib import Path

# 动态将项目根目录加入 sys.path，确保 pytest 能正确找到 sales_report 包
sys.path.insert(0, str(Path(__file__).parent.parent))