"""报表写出。本小步仅占位，不实现。"""

# TODO：定义 SHEET_ORDER 与 write_report(output_path, sheets)。
"""报表写出。"""
from pathlib import Path
import pandas as pd

from .exceptions import OutputExistsError, OutputWriteError

SHEET_ORDER = ["明细清洗后", "按销售员", "按地区", "总览"]


def write_report(output_path: Path, sheets: dict[str, pd.DataFrame]) -> None:
    """输出存在则抛 OutputExistsError；写入失败抛 OutputWriteError。"""
    # 1. 输出文件存在则报错，不覆盖
    if output_path.exists():
        raise OutputExistsError(f"输出文件已存在，拒绝覆盖：{output_path}。请手动删除或更换文件名。")

    # 2. 写入 Excel
    try:
        with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
            for sheet_name in SHEET_ORDER:
                df = sheets.get(sheet_name)
                if df is None:
                    raise ValueError(f"内部错误：缺少工作表 {sheet_name}")
                df.to_excel(writer, sheet_name=sheet_name, index=False)
    except Exception as exc:
        raise OutputWriteError(f"写入报表失败，可能文件被占用或路径无权限：{output_path}") from exc