"""被测对象 B：注册信息校验。

选它做第二个例子的原因：它有「合法的、非法的、边界上的」三类输入，
正好用来演示测试里最实用的两个技巧——**表格驱动（参数化）** 和 **测异常**。

业务规则：
  V1. 用户名去掉首尾空格后，长度必须在 3~20 之间。
  V2. 只能包含字母、数字、下划线。
  V3. 不能以数字开头。
  V4. 密码长度 ≥ 8，且必须同时含字母和数字。
  V5. 不合规时抛 ValueError，错误信息要说清是哪个问题（前端要直接显示给用户）。
"""

from __future__ import annotations

import re

USERNAME_MIN_LEN = 3
USERNAME_MAX_LEN = 20
PASSWORD_MIN_LEN = 8

_USERNAME_PATTERN = re.compile(r"^[A-Za-z0-9_]+$")


def validate_username(raw: str) -> str:
    """校验用户名，返回去掉首尾空格后的结果；不合规抛 ValueError。"""
    if not isinstance(raw, str):
        raise ValueError("用户名必须是字符串")

    name = raw.strip()  # 注意：先 strip 再校验长度，否则 "  ab  " 会被判成 6 个字符

    if not name:
        raise ValueError("用户名不能为空")

    # V1
    if not (USERNAME_MIN_LEN <= len(name) <= USERNAME_MAX_LEN):
        raise ValueError(
            f"用户名长度必须在 {USERNAME_MIN_LEN}~{USERNAME_MAX_LEN} 之间，当前 {len(name)}"
        )

    # V2
    if not _USERNAME_PATTERN.match(name):
        raise ValueError("用户名只能包含字母、数字、下划线")

    # V3
    if name[0].isdigit():
        raise ValueError("用户名不能以数字开头")

    return name


def validate_password(raw: str) -> str:
    """校验密码；不合规抛 ValueError。"""
    if not isinstance(raw, str):
        raise ValueError("密码必须是字符串")

    # V4
    if len(raw) < PASSWORD_MIN_LEN:
        raise ValueError(f"密码长度不能少于 {PASSWORD_MIN_LEN} 位")

    has_letter = any(ch.isalpha() for ch in raw)
    has_digit = any(ch.isdigit() for ch in raw)

    if not (has_letter and has_digit):
        raise ValueError("密码必须同时包含字母和数字")

    return raw
