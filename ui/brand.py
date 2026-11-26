"""SmartMart logo files and helpers."""

from __future__ import annotations

import base64
from functools import lru_cache
from pathlib import Path

IMAGES = Path(__file__).resolve().parent.parent / "images"
LOGO_PNG = IMAGES / "logo.png"
FAVICON_PNG = IMAGES / "favicon.png"


@lru_cache(maxsize=1)
def logo_data_uri() -> str:
    encoded = base64.b64encode((IMAGES / "logo.svg").read_bytes()).decode("ascii")
    return f"data:image/svg+xml;base64,{encoded}"


def logo_img(size: int, css_class: str = "bm-logo") -> str:
    return (
        f'<img class="{css_class}" src="{logo_data_uri()}" width="{size}" height="{size}" '
        'alt="SmartMart Prediction Engine logo">'
    )
