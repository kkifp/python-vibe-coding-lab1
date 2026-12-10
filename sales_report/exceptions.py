"""自定义异常体系。所有业务异常继承 SalesReportError，CLI 统一捕获并转中文提示。"""


class SalesReportError(Exception):
    """业务异常基类。"""


class InputFileNotFoundError(SalesReportError):
    """输入文件不存在。"""


class InputFileNotReadableError(SalesReportError):
    """输入文件不可读，或不是有效 xlsx。"""


class MissingColumnsError(SalesReportError):
    """缺少必需列。"""

    def __init__(self, missing: list[str], required: list[str]) -> None:
        self.missing = missing
        self.required = required
        super().__init__(
            f"缺少必需列：{', '.join(missing)}；"
            f"必需列为：{', '.join(required)}"
        )


class EmptyInputError(SalesReportError):
    """空文件，或只有表头没有数据行。"""


class NoValidDataError(SalesReportError):
    """清洗后无有效数据。"""


class OutputExistsError(SalesReportError):
    """输出文件已存在，拒绝覆盖。"""


class OutputWriteError(SalesReportError):
    """输出写入失败。"""
class NoValidDataError(SalesReportError):
    """清洗后无有效数据。"""