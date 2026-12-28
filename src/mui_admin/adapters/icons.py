"""Material UI's icons as inline SVG."""

import json
from functools import cache, lru_cache
from pathlib import Path

from django.utils.html import format_html
from django.utils.safestring import SafeString, mark_safe

from ..domain.icons import icon_key

_DATA = Path(__file__).resolve().parent.parent / "data" / "icons.json"
FALLBACK = "circle"


@cache
def _icons() -> dict[str, str]:
    return json.loads(_DATA.read_text(encoding="utf-8"))


def exists(name: str) -> bool:
    return icon_key(name) in _icons()


@lru_cache(maxsize=2048)
def _svg(key: str, css_class: str) -> SafeString:
    return format_html(
        '<svg class="icon{}" viewBox="0 0 24 24" aria-hidden="true">{}</svg>',
        f" {css_class}" if css_class else "",
        mark_safe(_icons().get(key) or _icons()[FALLBACK]),  # noqa: S308 (packaged data)
    )


def render_icon(name: object, css_class: str = "") -> SafeString:
    """The icon, or a neutral circle if the name is unknown. Without a name there is no icon."""
    return _svg(icon_key(str(name)), css_class) if name else mark_safe("")
