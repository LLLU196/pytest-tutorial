"""pytest 的「公共夹具仓库」。

【这一行最重要，记住它就够用了】
conftest.py 里定义的 fixture，**同目录及子目录下所有测试文件都能直接用**，
不需要任何 import。pytest 会自动发现这个文件。

所以这个文件的作用就是：把多个测试文件都要用的「准备数据」集中放一处，
避免每个测试文件都在那儿重复造一个 200 元的订单。
"""

from __future__ import annotations

import pytest

from src.coupon import calc_order


# ---------------------------------------------------------------------------
# fixture 的本质：一个「带名字的准备工作」。
#
# 测试函数的参数里写上 fixture 的名字，pytest 就会在跑这个测试之前调用它，
# 把返回值当作参数传进来。这叫依赖注入——测试不关心数据怎么来的，只管用。
# ---------------------------------------------------------------------------


@pytest.fixture
def order_factory():
    """订单工厂：传商品金额和是否会员，返回结算结果。

    为什么用「工厂」而不是直接返回一个固定订单？
    因为大多数测试都需要**自己指定金额**。如果 fixture 只返回 200 元订单，
    每个测试还得自己再改，那不如给一个能造任意订单的函数。
    """

    def _make(goods: float, *, member: bool = False):
        return calc_order(goods, member=member)

    return _make


@pytest.fixture
def low_tier_order():
    """一笔只命中「满 100 减 10」的订单（150 元）。

    这是一个「准备好了的样本数据」型 fixture：
    当很多测试都需要同一笔典型订单时，用一个 fixture 返回它，
    以后要改金额只改这一处。
    """
    return calc_order(150.0)


@pytest.fixture
def vip_order(order_factory):
    """一笔会员订单（200 元）：满减 + 会员折扣都命中。

    这里体现了 fixture 可以依赖另一个 fixture：
    vip_order 用到了 order_factory，pytest 会先把 order_factory 准备好再调它。
    """
    return order_factory(200.0, member=True)


@pytest.fixture
def sample_rows() -> list[dict]:
    """三行报表数据，第 5 课写 CSV 时用。"""
    return [
        {"order_no": "SO2026001", "goods": 150.0, "payable": 140.0},
        {"order_no": "SO2026002", "goods": 200.0, "payable": 170.0},
        {"order_no": "SO2026003", "goods": 500.0, "payable": 400.0},
    ]
