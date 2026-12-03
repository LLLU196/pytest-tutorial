"""第 5 课：隔离副作用（写文件 / 依赖时间 / 慢测试）。

【本课只讲三件事】
  1. tmp_path —— 要写文件时写到临时目录，别写进你的项目；
  2. monkeypatch —— 把「取当前时间」这类不确定的东西替换成固定值；
  3. @pytest.mark.slow —— 把慢测试标出来，平时跳过。

为什么必须处理副作用？
因为测试的第一要求是「可重复」。
一个会往项目目录写文件的测试，第二次跑时可能读到上次的残留；
一个依赖真实时间的测试，明早 8 点跑就可能失败。
这类测试跑一次绿、天天跑就开始飘，最后没人信它，整套测试就废了。

跑这一课：
    python -m pytest tests/test_5_isolation.py -v
"""

from __future__ import annotations

import time

import pytest

from src.report import REPORT_FIELDS, make_order_no, write_report


# ---------------------------------------------------------------------------
# 一、tmp_path：pytest 自动创建的临时目录
# ---------------------------------------------------------------------------


def test_write_report_creates_file(tmp_path, sample_rows):
    """tmp_path 是一个**每个测试独立的**临时目录（pathlib.Path 对象）。

    pytest 会在系统临时目录下建好它，跑完自动清理。
    你只管往里写，不用担心弄脏项目、也不用自己删。

    sample_rows 来自 conftest.py，是第 4 个 fixture。
    两个 fixture 可以同时写在参数里。
    """
    target = tmp_path / "reports" / "orders.csv"  # 注意：子目录还不存在

    result = write_report(target, sample_rows)

    # 断言 1：文件真的被创建了
    assert result.exists()
    # 断言 2：父目录也被自动创建了（write_report 里有 mkdir(parents=True)）
    assert result.parent.is_dir()
    # 断言 3：返回的路径就是传进去的路径
    assert result == target


def test_report_content_is_correct(tmp_path, sample_rows):
    """文件写出来了还不够，得检查内容对不对。

    这里用 utf-8-sig 读回来：写的时候加 BOM 是为了 Excel 不乱码，
    读的时候用同样的编码，读到的第一格才不会带个不可见字符。
    这个坑很隐蔽——用 utf-8 读 utf-8-sig 写的文件，表头会变成 "\\ufefforder_no"，
    然后你花两小时怀疑人生。
    """
    target = write_report(tmp_path / "orders.csv", sample_rows)

    text = target.read_text(encoding="utf-8-sig")
    lines = text.strip().splitlines()

    # 表头 + 3 行数据 = 4 行
    assert len(lines) == 1 + len(sample_rows)
    # 表头字段齐全
    assert lines[0] == ",".join(REPORT_FIELDS)
    # 第一行数据的订单号对得上
    assert lines[1].startswith("SO2026001")


def test_two_tests_do_not_share_tmp_dir(tmp_path):
    """每个测试拿到的 tmp_path 都是新的空目录。

    这行断言能过，就说明上一个测试写的文件不会跑来这里。
    """
    assert list(tmp_path.iterdir()) == []


# ---------------------------------------------------------------------------
# 二、monkeypatch：替换掉不确定的依赖
# ---------------------------------------------------------------------------


def test_order_no_uses_fixed_time(monkeypatch):
    """把 timestamp() 替换成固定值，订单号就变成可断言的了。

    如果不替换，make_order_no() 每次返回的都不一样，
    你只能断言「以 SO 开头」，测不出「时间戳被正确地拼进去了」。

    monkeypatch.setattr(模块, "函数名", 替代函数) 的写法要记住：
    第一个参数是**模块对象**（import 进来的那个），不是字符串。
    monkeypatch 会在测试结束后自动还原，不用自己收拾。
    """
    from src import report as report_module

    # 固定成 2026-01-01 00:00:00 UTC 这个时刻对应的秒数
    monkeypatch.setattr(report_module, "timestamp", lambda: 1767225600.0)

    assert make_order_no() == "SO1767225600"
    assert make_order_no("PO") == "PO1767225600"


def test_order_no_prefix_default(monkeypatch):
    """同一个替换可以复用在多个测试里——但要注意，每个测试都要重新替换。

    monkeypatch 的作用范围是「当前这个测试」，出了函数就还原。
    所以上一个测试的替换不会漏到这个测试来，下面这行必须再写一次。
    """
    from src import report as report_module

    monkeypatch.setattr(report_module, "timestamp", lambda: 1.0)

    assert make_order_no() == "SO1"


# ---------------------------------------------------------------------------
# 三、标记（marker）：把慢测试单独标出来
# ---------------------------------------------------------------------------
#
# pytest.ini 里已经声明了 slow 这个标记（没声明就用了会报警告）。
# 用法：
#     python -m pytest -m "not slow"     # 跳过慢测试，日常开发用这个
#     python -m pytest -m slow           # 只跑慢测试
#


@pytest.mark.slow
def test_heavy_loop():
    """假装这是个很慢的测试（真实项目里可能是压测、拉真实数据、起容器）。

    这里只 sleep 0.5 秒意思一下。加这个标记的目的不是它真的慢，
    而是让你亲手验证一次 -m 过滤是有效的。
    """
    start = time.perf_counter()
    total = sum(i * i for i in range(200_000))
    time.sleep(0.5)
    elapsed = time.perf_counter() - start

    assert total > 0
    assert elapsed >= 0.5


def test_fast_one():
    """对照用的普通测试，跑起来是毫秒级。"""
    assert 1 + 1 == 2
