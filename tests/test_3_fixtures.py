"""第 3 课：fixture —— 把「准备工作」从测试里搬出去。

【本课只讲三件事】
  1. fixture 就是「带名字的准备工作」，测试参数写上名字就能拿到它；
  2. 定义在 conftest.py 里的 fixture，全局不用 import；
  3. 一个 fixture 可以被多个测试共用，而且每个测试拿到的都是**全新的**（默认）。

跑这一课（注意 -v 会显示每个测试用了哪个 fixture）：
    python -m pytest tests/test_3_fixtures.py -v
"""

from __future__ import annotations

import pytest

from src.coupon import calc_order

# ---------------------------------------------------------------------------
# 先看「不用 fixture」时有多啰嗦
# ---------------------------------------------------------------------------


def test_cut_without_fixture():
    """不用 fixture 的写法：每次都要自己造数据。"""
    result = calc_order(150.0)
    assert result.full_cut == 10.0


def test_payable_without_fixture():
    """再来一个，于是同一行准备代码又抄了一遍。"""
    result = calc_order(150.0)
    assert result.payable == 140.0


# 两个测试都要「150 元订单」。现在只有两处，抄一抄也还行；
# 等你有了 20 个测试、金额还得从 150 改成 180 的时候，就知道疼了。


# ---------------------------------------------------------------------------
# 用 fixture 的写法：准备代码搬到 conftest.py，测试只剩「断言」
# ---------------------------------------------------------------------------


def test_full_cut_with_fixture(low_tier_order):
    """参数名 low_tier_order 对应 conftest.py 里的同名 fixture。

    pytest 看到这个参数名，就自动把 fixture 的返回值传进来。
    测试函数自己完全不知道 150 这个数字从哪来，也不需要知道。
    """
    assert low_tier_order.full_cut == 10.0


def test_payable_with_fixture(low_tier_order):
    """第二个测试复用同一个 fixture，不用再写一遍准备代码。"""
    assert low_tier_order.payable == 140.0


def test_vip_order_fixture(vip_order):
    """这个 fixture 自己又依赖了 order_factory（见 conftest.py）。

    fixture 之间可以层层依赖，pytest 会按依赖顺序依次准备好，
    这叫「依赖链」。复杂项目里正是靠它把环境一块块搭起来的。
    """
    assert vip_order.full_cut == 30.0
    assert vip_order.member_cut == 8.5
    assert vip_order.payable == 161.5


# ---------------------------------------------------------------------------
# 关键概念：默认每个测试拿到的都是全新的 fixture
# ---------------------------------------------------------------------------


def test_fixture_is_fresh_each_time_a(low_tier_order):
    """往 fixture 给的订单上乱改一通，模拟「某个测试污染了数据」。"""
    low_tier_order.payable = 1.0
    assert low_tier_order.payable == 1.0


def test_fixture_is_fresh_each_time_b(low_tier_order):
    """上一个测试改过它，但这个测试拿到的仍然是干净的新对象。

    这是 pytest 的默认行为（fixture 作用域 = function，每个测试重建一次）。
    如果没有这个保证，测试之间就会互相影响，出现「单独跑能过、一起跑就挂」的鬼故事。
    下面这个断言能过，说明确实没被污染。
    """
    assert low_tier_order.payable == 140.0


# ---------------------------------------------------------------------------
# 补充：作用域 scope
# ---------------------------------------------------------------------------
#
# 上面都是 function 作用域（每个测试重建一次）。如果准备成本很高
# （比如启动一个数据库连接），可以声明更宽的作用域：
#
#     @pytest.fixture(scope="module")   # 一个文件里所有测试共用一个
#     @pytest.fixture(scope="session")  # 整次运行只建一次
#
# 代价是：共享 = 可能互相污染。所以规则很简单——
# **默认用 function；只有在实测发现准备太慢时，才往上调，并确认这个对象是只读的。**
