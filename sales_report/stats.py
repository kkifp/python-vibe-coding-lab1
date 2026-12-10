"""聚合统计。本小步仅占位，不实现。"""

# TODO：build_detail / build_by_salesperson / build_by_region / build_overview。
"""聚合统计与报表数据构建。"""
import pandas as pd
from .cleaner import CleaningStats


def build_detail(clean_df: pd.DataFrame) -> pd.DataFrame:
    """生成明细表：新增销售额列，并保留2位小数。"""
    detail_df = clean_df.copy()
    detail_df['销售额'] = (detail_df['数量'] * detail_df['单价']).round(2)
    return detail_df


def build_by_salesperson(detail_df: pd.DataFrame) -> pd.DataFrame:
    """按销售员汇总销售额，降序排列。"""
    # 按销售员分组求和，重置索引，保留2位小数
    result = detail_df.groupby('销售员', as_index=False)['销售额'].sum()
    result['销售额'] = result['销售额'].round(2)
    result = result.sort_values(by='销售额', ascending=False).reset_index(drop=True)
    return result


def build_by_region(detail_df: pd.DataFrame) -> pd.DataFrame:
    """按地区汇总销售额，降序排列。"""
    result = detail_df.groupby('地区', as_index=False)['销售额'].sum()
    result['销售额'] = result['销售额'].round(2)
    result = result.sort_values(by='销售额', ascending=False).reset_index(drop=True)
    return result


def build_overview(detail_df: pd.DataFrame, stats: CleaningStats) -> pd.DataFrame:
    """构建总览表（单行）。"""
    total_sales = round(detail_df['销售额'].sum(), 2)

    # 获取月份范围：把日期转换为月份字符串
    dates = pd.to_datetime(detail_df['日期'])
    min_month = dates.min().strftime('%Y-%m')
    max_month = dates.max().strftime('%Y-%m')
    month_range = min_month if min_month == max_month else f"{min_month} 至 {max_month}"

    # 组装总览数据字典
    data = {
        "统计月份": [month_range],
        "原始行数": [stats.original_rows],
        "删除缺失行数": [stats.missing_removed],
        "剔除数量异常数": [stats.qty_invalid_removed],
        "单价<=0提示数": [stats.price_nonpositive_count],
        "剔除非法日期数": [stats.invalid_date_removed],
        "去重删除数": [stats.duplicate_removed],
        "有效行数": [stats.valid_rows],
        "月度销售额总额": [total_sales]
    }
    return pd.DataFrame(data)