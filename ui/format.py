"""Display helpers for page numbers. Strings are shown as written."""

from __future__ import annotations

from html import escape


def esc(value: object) -> str:
    if value is None:
        return ""
    return escape(str(value))


def text(value: object, fallback: str = "—") -> str:
    if value is None or value == "":
        return fallback
    return str(value)


def money(value: object, *, approx: bool = False) -> str:
    if isinstance(value, str):
        return value
    if value is None:
        return "—"
    number = float(value)
    sign = "-" if number < 0 else ""
    magnitude = abs(number)
    if magnitude >= 1_000_000:
        body = f"${magnitude / 1_000_000:.2f}M"
    elif magnitude >= 100 and abs(magnitude - round(magnitude)) < 0.005:
        body = f"${magnitude:,.0f}"
    else:
        body = f"${magnitude:,.2f}"
    prefix = "~" if approx else ""
    return f"{prefix}{sign}{body}"


def signed_money(value: object) -> str:
    if isinstance(value, str):
        return value
    if value is None:
        return "—"
    number = float(value)
    if number > 0:
        return f"+{money(number)}"
    if number < 0:
        return f"-{money(abs(number))}"
    return money(0)


def signed_number(value: object, digits: int = 2) -> str:
    if isinstance(value, str):
        return value
    if value is None:
        return "—"
    return f"{float(value):+,.{digits}f}"


def compact_count(value: object) -> str:
    if isinstance(value, str):
        return value
    if value is None:
        return "—"
    number = float(value)
    if number >= 1000 and abs(number - round(number)) < 0.001:
        return f"{int(round(number)):,}"
    return f"{number:,.2f}"
