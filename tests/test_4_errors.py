"""第 4 课：测异常 & 测边界。

【本课只讲两件事】
  1. 用 pytest.raises 断言「这里应该报错」，而不是让测试直接把异常抛挂；
  2. 边界值是 bug 的高发区，每个 >= 都要测「刚好」和「差一点」。

为什么异常也要测？
因为「程序崩得对」和「算得对」一样重要。一个校验函数如果对非法输入
静默返回 None，比抛异常危险得多——它会把错误带到下游，几天后才在别处炸。

跑这一课：
    python -m pytest tests/test_4_errors.py -v
"""

from __future__ import annotations

import pytest

from src.coupon import calc_order
from src.signup import validate_username


# ---------------------------------------------------------------------------
# 基本用法：pytest.raises
# ---------------------------------------------------------------------------


def test_negative_goods_raises():
    """规则 R6：商品金额不能为负。

    with pytest.raises(ValueError):
        这行代码应该抛异常

    如果没抛，测试失败（很好：说明校验丢了）；
    如果抛了别的类型（比如 TypeError），也算失败（也正确：约定就是 ValueError）。
    """
    with pytest.raises(ValueError):
        calc_order(-1.0)


def test_negative_goods_error_message_is_helpful():
    """进阶：把异常对象接出来，检查错误信息里有没有关键内容。

    match= 后面是**正则表达式**，不是纯文本。里面的 . * + ( ) 要转义。
    这里我只匹配「不能为负」这个关键词，而不是整句原文——
    这样产品经理把文案从「商品金额不能为负」改成「金额不能是负数」时，
    测试也不会红。断言「意思对」比断言「字一模一样」更耐用。
    """
    with pytest.raises(ValueError, match="不能为负"):
        calc_order(-0.01)


def test_zero_goods_is_allowed():
    """注意和上一条的区别：0 是合法的（规则 R4 允许空订单），负数才非法。

    这就是边界思维：0 和 -0.01 只差一点点，但一个是合法、一个是异常。
    写测试时必须把这种「差一点」的点各测一次。
    """
    result = calc_order(0.0)
    assert result.payable == 0.0


# ---------------------------------------------------------------------------
# 边界值：把「刚好」和「差一点」成对地测
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "goods, expect_raise",
    [
        (-0.01, True),   # 差一点就是负数 → 该报错
        (0.0, False),    # 边界，合法
        (0.01, False),   # 过边界，合法
    ],
    ids=["负一分", "零", "正一分"],
)
def test_zero_boundary(goods: float, expect_raise: bool):
    """R6 与 R4 的交界处。

    参数化的好处在这里特别明显：三个场景写在一起，
    一眼就能看出「零点两侧行为不同」这个设计意图。
    """
    if expect_raise:
        with pytest.raises(ValueError):
            calc_order(goods)
    else:
        assert calc_order(goods).payable >= 0


# ---------------------------------------------------------------------------
# 异常文案的匹配：怎么写得又准又不脆弱
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "raw, pattern",
    [
        ("ab", "长度必须"),        # 太短
        ("a" * 21, "长度必须"),     # 太长
        ("张三丰", "只能包含"),     # 中文（3 个字，先过了长度这关才轮到字符检查）
        ("1abc", "不能以数字开头"),  # 数字开头
        ("   ", "不能为空"),        # 全空格
    ],
    ids=["太短", "太长", "含中文", "数字开头", "全是空格"],
)
def test_username_errors(raw: str, pattern: str):
    """规则 V5：每种不合规都要给出对应的错误原因。

    注意这里每个用例的 pattern 不同——这不只是「测有没有报错」，
    而是在测「报的错误对不对」。因为前端要把这句话直接显示给用户，
    报错报错了原因，用户体验就砸了。
    """
    with pytest.raises(ValueError, match=pattern):
        validate_username(raw)


# ---------------------------------------------------------------------------
# ⚠️ 一个必须知道的坑：宽度和长度
# ---------------------------------------------------------------------------


def test_chinese_char_count():
    """「张三」长度是 2 还是 3？

    len("张三") == 2 —— Python 按字符算，所以是 2，属于「太短」。
    但如果是 emoji 或者带组合字符的姓名，len() 的结果可能和你以为的不一样。
    真正面向用户的长度校验，应该用 grapheme 簇来数，而不是 len()。

    这个测试存在的意义是：**把「当前实现的真实行为」固定下来**，
    提醒后来的人「这里有个已知的局限」。这类测试常被称为「特征测试」。
    """
    assert len("张三") == 2

    with pytest.raises(ValueError, match="长度必须"):
        validate_username("张三")
