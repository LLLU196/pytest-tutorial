"""第 2 课：表格驱动测试（参数化）—— 最省力也最有用的技巧。

【本课只讲一件事】
同一套逻辑要验很多组输入时，不要复制粘贴十个测试函数，写一张表。

    @pytest.mark.parametrize("参数名", [第1组, 第2组, ...])

pytest 会把每一组数据**当成一个独立的测试**跑，失败时只挂那一行，
其它行照样跑完。这是它和「一个测试里写 for 循环」最本质的区别。

跑这一课：
    python -m pytest tests/test_2_parametrize.py -v
"""

from __future__ import annotations

import pytest

from src.coupon import calc_order
from src.signup import validate_password, validate_username


# ---------------------------------------------------------------------------
# 例 1：满减档位表——把规则 R1 直接抄成一张表
# ---------------------------------------------------------------------------
#
# 每一行是 (商品金额, 期望满减)。注意我特意把**每个档位的边界**都放进来了：
# 99.99 不命中、100 命中；199.99 还是 10、200 变成 30……
# 边界值最容易写错代码（>= 写成 >），也最容易漏测。

@pytest.mark.parametrize(
    "goods, expected_cut",
    [
        (0.0, 0.0),        # R4 空订单，一档都不命中
        (99.99, 0.0),      # 差 1 分不命中「满 100」——典型边界
        (100.0, 10.0),     # 刚好命中「满 100」
        (199.99, 10.0),    # 差点到 200，仍是 10
        (200.0, 30.0),     # 刚好命中「满 200」
        (499.99, 30.0),    # 差点到 500，仍是 30
        (500.0, 100.0),    # 刚好命中「满 500」
        (1000.0, 100.0),   # 超高档位也只取最高一档，不叠加
    ],
    ids=[
        "空订单",
        "差1分不满100",
        "刚好满100",
        "差1分不满200",
        "刚好满200",
        "差1分不满500",
        "刚好满500",
        "超高档不叠加",  # ids 让报告里显示中文名，比 0/1/2 好读一百倍
    ],
)
def test_full_cut_tiers(goods: float, expected_cut: float):
    """规则 R1：满减只取最高一档。"""
    assert calc_order(goods).full_cut == expected_cut


# ---------------------------------------------------------------------------
# 例 2：运费规则 R3 + R4
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "goods, expected_shipping",
    [
        (0.0, 0.0),      # R4：空订单不发货，不收运费
        (98.99, 10.0),   # 差 1 分钱不包邮
        (99.0, 0.0),     # 刚好包邮
        (5000.0, 0.0),
    ],
    ids=["空订单免运费", "差1分不包邮", "刚好包邮", "大额包邮"],
)
def test_shipping_rule(goods: float, expected_shipping: float):
    """规则 R3 / R4：运费。"""
    assert calc_order(goods).shipping == expected_shipping


# ---------------------------------------------------------------------------
# 例 3：会员折扣 R2——注意「只对商品打折、运费不参与」
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "goods, member, expected_payable",
    [
        (200.0, False, 170.0),   # 非会员：200 - 30 = 170
        (200.0, True, 161.5),    # 会员：(200-30)=170，减 170*5%=8.5，包邮 → 161.5
        (50.0, False, 60.0),     # 不够 100 不减、不到 99 要运费：50 + 10 = 60
        (50.0, True, 57.5),      # 50 - 2.5 + 10 = 57.5，运费没被打折，验证 R2
    ],
    ids=["非会员200", "会员200", "非会员50含运费", "会员50不含运费折扣"],
)
def test_member_discount(goods: float, member: bool, expected_payable: float):
    """规则 R2：会员 95 折，在满减之后算，运费不参与。"""
    assert calc_order(goods, member=member).payable == expected_payable


# ---------------------------------------------------------------------------
# 例 4：合法的用户名——一张表全是「应该通过」的
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "raw, expected",
    [
        ("alice", "alice"),          # 普通
        ("  alice  ", "alice"),      # 首尾空格被去掉（规则 V1 先说 strip 再判长度）
        ("a_b_1", "a_b_1"),          # 下划线允许
        ("abc", "abc"),              # 刚好 3 位——下边界
        ("a" * 20, "a" * 20),        # 刚好 20 位——上边界
    ],
    ids=["普通", "首尾空格", "含下划线", "最小长度3", "最大长度20"],
)
def test_valid_username(raw: str, expected: str):
    """规则 V1~V3 的「合法」侧。"""
    assert validate_username(raw) == expected


# ---------------------------------------------------------------------------
# 例 5：参数化 + 测异常一起用（异常在第 4 课细讲，这里先看一眼效果）
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "raw",
    ["ab", "a" * 21, "张三", "1abc", "a b", "   "],
    ids=["太短", "太长", "含中文", "数字开头", "含空格", "全是空格"],
)
def test_invalid_username_raises(raw: str):
    """规则 V5：不合规就抛 ValueError。

    注意这里断言的是「抛了 ValueError」，而不是断言错误文案的全文。
    文案会随产品改，断言全文会让测试天天红灯。第 4 课会讲怎么折中。
    """
    with pytest.raises(ValueError):
        validate_username(raw)


@pytest.mark.parametrize(
    "pwd",
    ["short1", "abcdefgh", "12345678"],
    ids=["不足8位", "纯字母", "纯数字"],
)
def test_invalid_password_raises(pwd: str):
    """规则 V4：密码至少 8 位且同时含字母和数字。"""
    with pytest.raises(ValueError):
        validate_password(pwd)
