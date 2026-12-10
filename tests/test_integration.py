import pytest
import pandas as pd
from pathlib import Path
import os
import time

# 引入业务模块
from sales_report.cleaner import load_and_clean
from sales_report.stats import build_detail, build_by_salesperson, build_by_region, build_overview
from sales_report.writer import write_report
from sales_report.exceptions import (
    EmptyInputError,
    MissingColumnsError,
    NoValidDataError,
    OutputExistsError
)


# ---------------- 工具函数 ----------------
def create_excel(path: Path, data: list[dict], columns: list[str] = None):
    """快速生成测试 Excel 文件的辅助函数。"""
    df = pd.DataFrame(data, columns=columns)
    df.to_excel(path, index=False)


# ---------------- 1. 正常用例 ----------------
def test_normal_flow(tmp_path):
    """测试正常流程：清洗后行数、销售额、各维度汇总、总览总额、不修改原始文件。"""
    input_file = tmp_path / "raw.xlsx"
    output_file = tmp_path / "report.xlsx"

    # 构造小样例：2条有效数据 + 1条完全重复数据
    data = [
        {"日期": "2023-10-01", "销售员": "张三", "产品": "A", "数量": 2, "单价": 10.0, "地区": "华东"},
        {"日期": "2023-10-02", "销售员": "李四", "产品": "B", "数量": 1, "单价": 20.0, "地区": "华南"},
        {"日期": "2023-10-01", "销售员": "张三", "产品": "A", "数量": 2, "单价": 10.0, "地区": "华东"}  # 重复行
    ]
    create_excel(input_file, data)

    # 记录原始文件的修改时间，用于验证“不修改原始文件”
    original_mtime = os.path.getmtime(input_file)

    # 1. 执行清洗
    clean_df, stats = load_and_clean(input_file)
    assert stats.original_rows == 3
    assert stats.duplicate_removed == 1
    assert stats.valid_rows == 2

    # 2. 执行统计：销售额验证
    detail_df = build_detail(clean_df)
    # 张三 2*10=20，李四 1*20=20，总计 40
    assert detail_df["销售额"].sum() == 40.0

    # 3. 执行统计：按销售员和按地区汇总验证
    by_sp = build_by_salesperson(detail_df)
    assert len(by_sp) == 2
    assert by_sp.loc[by_sp["销售员"] == "张三", "销售额"].iloc[0] == 20.0

    by_region = build_by_region(detail_df)
    assert len(by_region) == 2
    assert by_region.loc[by_region["地区"] == "华南", "销售额"].iloc[0] == 20.0

    # 4. 执行统计：总览总额验证
    overview = build_overview(detail_df, stats)
    assert overview["月度销售额总额"].iloc[0] == 40.0
    assert overview["有效行数"].iloc[0] == 2

    # 5. 执行输出
    sheets = {
        "明细清洗后": detail_df,
        "按销售员": by_sp,
        "按地区": by_region,
        "总览": overview
    }
    write_report(output_file, sheets)
    assert output_file.exists()

    # 6. 验证“不修改原始文件”
    time.sleep(0.1)  # 防止文件系统时间精度导致误判
    assert os.path.getmtime(input_file) == original_mtime


# ---------------- 2. 边界与异常用例 ----------------

def test_empty_file(tmp_path):
    """异常用例 1：空文件（只有表头没有数据）。"""
    input_file = tmp_path / "empty.xlsx"
    create_excel(input_file, [], columns=["日期", "销售员", "产品", "数量", "单价", "地区"])

    with pytest.raises(EmptyInputError) as exc_info:
        load_and_clean(input_file)
    assert "输入文件为空" in str(exc_info.value)


def test_missing_columns(tmp_path):
    """异常用例 2：缺必需列。"""
    input_file = tmp_path / "missing_col.xlsx"
    # 故意漏掉“地区”列
    create_excel(input_file, [{"日期": "2023-10-01"}], columns=["日期", "销售员", "产品", "数量", "单价"])

    with pytest.raises(MissingColumnsError) as exc_info:
        load_and_clean(input_file)
    assert "缺少必需列：地区" in str(exc_info.value)


def test_no_valid_data(tmp_path):
    """异常用例 3：无有效数据（全被洗掉）。"""
    input_file = tmp_path / "bad_data.xlsx"
    # 数量全为负数，清洗后有效行数为0
    create_excel(input_file, [
        {"日期": "2023-10-01", "销售员": "张三", "产品": "A", "数量": -1, "单价": 10, "地区": "华东"}
    ])

    with pytest.raises(NoValidDataError) as exc_info:
        load_and_clean(input_file)
    assert "清洗后无有效数据" in str(exc_info.value)


def test_output_exists(tmp_path):
    """异常用例 4：输出文件已存在，拒绝覆盖。"""
    output_file = tmp_path / "report.xlsx"
    output_file.touch()  # 模拟文件已存在

    with pytest.raises(OutputExistsError) as exc_info:
        write_report(output_file, {})
    assert "输出文件已存在" in str(exc_info.value)