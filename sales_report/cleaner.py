"""行级清洗。本小步仅占位，不实现。"""

# TODO：定义 CleaningStats 与 clean(df)。
"""行级清洗与数据整合。"""
from dataclasses import dataclass
from pathlib import Path
import pandas as pd
import numpy as np

from .loader import load_raw, REQUIRED_COLUMNS
from .exceptions import NoValidDataError


@dataclass
class CleaningStats:
    """清洗统计数据。"""
    original_rows: int = 0
    missing_removed: int = 0
    qty_invalid_removed: int = 0
    price_nonpositive_count: int = 0
    invalid_date_removed: int = 0
    duplicate_removed: int = 0
    valid_rows: int = 0


def load_and_clean(input_path: Path) -> tuple[pd.DataFrame, CleaningStats]:
    """读取原始数据并清洗，返回清洗后的数据和统计信息。"""
    # 1. 调用 loader 读取，并做文件级校验（包括缺列、空文件等）
    df = load_raw(input_path)
    stats = CleaningStats(original_rows=len(df))

    # 复制一份，避免修改原始引用
    df_work = df.copy()

    # 2. 清洗文本字段：去除首尾空格，并将空字符串转为 NaN（拍板：空字符串算缺失）
    for col in REQUIRED_COLUMNS:
        df_work[col] = df_work[col].apply(lambda x: str(x).strip() if pd.notna(x) else np.nan)
        df_work[col] = df_work[col].replace('', np.nan)

    # 3. 类型转换（拍板：非数值数量/单价视为缺失剔除，日期非法剔除）
    df_work['数量'] = pd.to_numeric(df_work['数量'], errors='coerce')
    df_work['单价'] = pd.to_numeric(df_work['单价'], errors='coerce')

    # 日期解析：解析失败的（且原始值不为空）记录为非法日期
    date_parsed = pd.to_datetime(df_work['日期'], errors='coerce')
    invalid_date_mask = df_work['日期'].notna() & date_parsed.isna()
    stats.invalid_date_removed = int(invalid_date_mask.sum())
    df_work = df_work[~invalid_date_mask]  # 剔除非法日期

    # 4. 删除关键字段缺失行（此时非数值已变NaN，空串已变NaN，一并被删）
    # 注意：由于日期列在 loader 里全是字符串读的，这里保留原始日期字符串，只要不为 NaT 即可
    mask_missing = df_work[REQUIRED_COLUMNS].isna().any(axis=1)
    stats.missing_removed = int(mask_missing.sum())
    df_work = df_work[~mask_missing]

    # 5. 剔除数量 <= 0
    mask_qty = df_work['数量'] <= 0
    stats.qty_invalid_removed = int(mask_qty.sum())
    df_work = df_work[~mask_qty]

    # 6. 单价 <= 0（拍板：仅提示，不剔除）
    stats.price_nonpositive_count = int((df_work['单价'] <= 0).sum())

    # 7. 按全字段去重（顺序放在最后）
    before_dedup = len(df_work)
    df_work = df_work.drop_duplicates(subset=REQUIRED_COLUMNS)
    stats.duplicate_removed = before_dedup - len(df_work)

    # 8. 记录有效行数
    stats.valid_rows = len(df_work)

    # 9. 无有效数据异常（拍板：给出明确报错）
    if stats.valid_rows == 0:
        raise NoValidDataError("清洗后无有效数据，请检查原始表的数据或清洗规则。")

    return df_work, stats