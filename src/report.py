"""被测对象 C：报表落盘 + 订单号生成。

这个模块存在的唯一目的，是演示测试里两个绕不开的「副作用」问题：
  1. 写文件 —— 测试不能往项目目录里乱写，也不能依赖上一次跑剩下的文件；
  2. 依赖时间 —— 含时间戳的函数如果每次都取真实时间，断言就没法写。

解法分别是 pytest 的 tmp_path 夹具和 monkeypatch。
具体怎么用看 tests/test_5_isolation.py，这里的代码本身没什么花头。
"""

from __future__ import annotations

import csv
import time
from pathlib import Path

#: 报表字段，写死在模块里，测试可以 import 来校验表头
REPORT_FIELDS = ["order_no", "goods", "payable"]


def timestamp() -> float:
    """取当前时间戳。

    单独抽成一个函数而不是直接调 time.time()，是为了让测试能替换掉它。
    这类「因为要可测所以多写一层」的做法在工程里很常见，不算过度设计。
    """
    return time.time()


def make_order_no(prefix: str = "SO") -> str:
    """生成订单号：前缀 + 秒级时间戳。"""
    return f"{prefix}{int(timestamp())}"


def write_report(path: str | Path, rows: list[dict]) -> Path:
    """把订单列表写成 CSV，返回写入的文件路径。

    用 utf-8-sig 编码，是为了让 Excel 双击打开时中文不乱码
    （Windows 上这是真事：普通 utf-8 的 CSV 在 Excel 里会变乱码）。
    """
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=REPORT_FIELDS)
        writer.writeheader()
        writer.writerows(rows)

    return path
