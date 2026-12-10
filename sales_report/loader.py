"""数据读取与文件级校验。本小步仅占位，不实现。"""

# TODO(下一小步)：定义 REQUIRED_COLUMNS 与 load_raw(input_path)。
"""数据读取与文件级校验。"""
from pathlib import Path
import pandas as pd

from .exceptions import (
    InputFileNotFoundError,
    InputFileNotReadableError,
    EmptyInputError,
    MissingColumnsError,
)

# 必需列常量
REQUIRED_COLUMNS = ["日期", "销售员", "产品", "数量", "单价", "地区"]

def load_raw(input_path: Path) -> pd.DataFrame:
    """校验存在/可读/非空/必需列，返回原始DataFrame；不修改文件。"""
    # 1. 检查文件是否存在
    if not input_path.exists():
        raise InputFileNotFoundError(f"找不到输入文件：{input_path}")

    # 2. 检查文件是否可读 / 是否为有效 Excel
    try:
        # 读取所有列都先当字符串读
        df = pd.read_excel(input_path, dtype=str)
    except Exception as exc:
        raise InputFileNotReadableError(f"无法读取 Excel 文件，请确认文件未损坏或被占用：{input_path}") from exc

    # 3. 检查空文件 (0行 或 只有表头没有数据行)
    if df.empty:
        raise EmptyInputError(f"输入文件为空，或只有表头没有数据行：{input_path}")

    # 4. 去除列名的前后空格
    df.columns = df.columns.str.strip()

    # 5. 检查必需列
    missing_cols = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing_cols:
        raise MissingColumnsError(missing=missing_cols, required=REQUIRED_COLUMNS)

    return df