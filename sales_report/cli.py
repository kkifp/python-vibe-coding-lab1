"""CLI 入口：参数解析、流程编排、异常翻译。

本小步只搭骨架：--help 与参数解析可用，业务逻辑留 TODO。
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .exceptions import SalesReportError


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="sales_report",
        description="读取 sales_raw.xlsx，清洗后生成 report.xlsx（含4个工作表）。",
    )
    parser.add_argument(
        "--input",
        "-i",
        required=True,
        type=Path,
        help="原始销售数据 xlsx 路径（只读，不修改）。",
    )
    parser.add_argument(
        "--output",
        "-o",
        type=Path,
        default=Path("report.xlsx"),
        help="输出报表路径，默认 report.xlsx；文件已存在时报错退出。",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        return run(args.input, args.output)
    except SalesReportError as exc:
        print(f"[错误] {exc}", file=sys.stderr)
        return 1



from .cleaner import load_and_clean
from .stats import build_detail, build_by_salesperson, build_by_region, build_overview
from .writer import write_report


def run(input_path: Path, output_path: Path) -> int:
    print(f"正在读取并清洗文件：{input_path} ...")
    df, stats = load_and_clean(input_path)

    print("正在计算统计维度 ...")
    detail_df = build_detail(df)
    df_salesperson = build_by_salesperson(detail_df)
    df_region = build_by_region(detail_df)
    df_overview = build_overview(detail_df, stats)

    print(f"正在生成报表文件：{output_path} ...")
    sheets = {
        "明细清洗后": detail_df,
        "按销售员": df_salesperson,
        "按地区": df_region,
        "总览": df_overview
    }
    write_report(output_path, sheets)

    print("\n[成功] 报表生成完毕！")
    print(f"文件路径：{output_path.resolve()}")
    print(f"总览：有效行数 {stats.valid_rows} 行，月度总额 {df_overview['月度销售额总额'].iloc[0]} 元")
    if stats.price_nonpositive_count > 0:
        print(f"提示：单价<=0 的行共 {stats.price_nonpositive_count} 行，已保留，请人工复核。")
    return 0
# 确保顶部引入了 sys
import sys
from .exceptions import SalesReportError

def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        return run(args.input, args.output)
    except SalesReportError as exc:
        # 业务异常：打印友好的中文提示，返回非0退出码
        print(f"\n[错误] {exc}", file=sys.stderr)
        return 1
    except Exception as exc:
        # 非预期的系统异常：不吞异常，但给普通用户展示简短提示，防止满屏报错
        print(f"\n[系统错误] 发生未预期的异常：{exc}", file=sys.stderr)
        print("建议：请检查输入文件格式或联系管理员。", file=sys.stderr)
        # 这里不打印堆栈，如果需要保留现场，可以返回2以示区分
        return 2