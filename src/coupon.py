"""被测对象 A：订单金额计算（模拟一个小电商的结算逻辑）。

【先看这一段，再看代码】

写测试的人最容易犯的错误，是「照着代码写测试」——代码怎么算，测试就断言什么。
那样只能证明「代码还和刚才一样」，不能证明「代码是对的」。

正确做法是：**先把业务规则抄下来，再给每一条规则写用例**。
所以我把规则原文放在这里，后面 tests/ 里每一条断言都能对应回下面某一行。

业务规则：
  R1. 满减档位：满 100 减 10，满 200 减 30，满 500 减 100，只取最高一档，不叠加。
  R2. 会员额外 95 折：在满减之后计算，只对商品金额打折，运费不参与折扣。
  R3. 运费：商品金额 ≥ 99 元包邮，否则收 10 元。
  R4. 空订单（商品金额为 0）不发货，运费为 0。
  R5. 最终实付金额不能低于 0。
  R6. 商品金额不能为负数，为负数属于调用方 bug，直接抛异常。
"""

from __future__ import annotations

from dataclasses import dataclass

# ---- 规则参数集中放在这里，测试也可以 import 它们，避免测试里写死魔法数字 ----

#: 满减档位表，按门槛从高到低排列（代码依赖这个顺序：先命中的就是最高档）
FULL_CUT_TIERS: list[tuple[float, float]] = [
    (500.0, 100.0),
    (200.0, 30.0),
    (100.0, 10.0),
]

FREE_SHIPPING_THRESHOLD = 99.0  # 满这个金额包邮
SHIPPING_FEE = 10.0            # 不包邮时的运费
MEMBER_DISCOUNT_RATE = 0.05    # 会员额外 95 折 = 减 5%


@dataclass
class OrderResult:
    """结算结果。

    把每一项都拆开返回，而不是只返回一个「实付金额」，原因很实际：
    一旦测试失败，你能立刻看出是**满减算错了**还是**运费算错了**，
    而不是只知道「总额多了 10 块」。这个设计是给测试留的接口。
    """

    goods: float        # 商品原价
    full_cut: float     # 满减金额
    member_cut: float   # 会员折扣金额
    shipping: float     # 运费
    payable: float      # 实付 = 商品 - 满减 - 会员折扣 + 运费


def _money(value: float) -> float:
    """金额统一保留 2 位小数。

    加 1e-9 是为了绕开浮点误差，比如 round(2.675, 2) 在 Python 里得 2.67 而不是 2.68。
    这类「看起来该相等却不相等」的问题，是金额测试最常见的失败原因。
    """
    return round(value + 1e-9, 2)


def calc_order(goods: float, *, member: bool = False) -> OrderResult:
    """计算一笔订单的结算结果。

    :param goods:  商品金额（元）
    :param member: 是否会员
    :raises ValueError: 商品金额为负数时
    """
    # R6：负数金额是调用方的 bug，早失败早发现，不要静默返回 0
    if goods < 0:
        raise ValueError(f"商品金额不能为负：{goods}")

    # R1：只取最高一档，所以从高到低遍历，命中就 break
    full_cut = 0.0
    for threshold, amount in FULL_CUT_TIERS:
        if goods >= threshold:
            full_cut = amount
            break

    after_cut = goods - full_cut

    # R2：会员折扣在满减之后算，且只对商品部分打折（运费不参与）
    member_cut = _money(after_cut * MEMBER_DISCOUNT_RATE) if member else 0.0

    # R3 / R4：运费
    if goods == 0:
        shipping = 0.0
    elif goods >= FREE_SHIPPING_THRESHOLD:
        shipping = 0.0
    else:
        shipping = SHIPPING_FEE

    # R5：兜底，实付不为负（比如未来加了更大额优惠券也不会算出负数）
    payable = max(0.0, _money(after_cut - member_cut + shipping))

    return OrderResult(
        goods=goods,
        full_cut=full_cut,
        member_cut=member_cut,
        shipping=shipping,
        payable=payable,
    )
