"""From theme settings to Material UI's variables and the stylesheet that sets them."""

import hashlib
import re
from collections.abc import Mapping
from dataclasses import dataclass, field

from .colors import NUMBER, WHITE, hexadecimal, shade
from .errors import ThemeError
from .palette import dark_tokens, light_tokens, neutral_of, scale_of

_TOKEN = re.compile(r"(?:--)?[a-z][a-z0-9.-]*\Z", re.IGNORECASE)
_FUNCTION_COLOR = re.compile(
    r"(?:oklch|oklab|lch|lab|hsl|hsla|hwb|rgb|rgba|color)\([a-z0-9.,%/+\s-]+\)\Z", re.IGNORECASE
)
_HEX_COLOR = re.compile(r"#(?:[0-9a-f]{3,4}|[0-9a-f]{6}|[0-9a-f]{8})\Z", re.IGNORECASE)
_CHANNELS = re.compile(r"\d{1,3}[\s,]+\d{1,3}[\s,]+\d{1,3}\Z")
_REFERENCE = re.compile(r"var\(--[a-z0-9-]+\)\Z", re.IGNORECASE)
_NAME = re.compile(r"[a-z]+\Z", re.IGNORECASE)
_LENGTH = re.compile(rf"(?:0|{NUMBER}(?:px|rem|em))\Z")

COLORS = ("primary", "secondary", "error", "warning", "info", "success")
PALETTE = "--mui-palette-"


@dataclass(frozen=True, slots=True)
class Theme:
    light: Mapping[str, str] = field(default_factory=dict)
    dark: Mapping[str, str] = field(default_factory=dict)
    radius: str | None = None

    def __bool__(self) -> bool:
        return bool(self.light or self.dark or self.radius)


def css_color(value: object) -> str:
    """A colour that is safe to write into a stylesheet. `R G B` channels are accepted as well."""
    text = str(value).strip()
    if _CHANNELS.match(text):
        return f"rgb({' '.join(re.split(r'[ ,]+', text))})"
    if any(p.match(text) for p in (_FUNCTION_COLOR, _HEX_COLOR, _REFERENCE, _NAME)):
        return text
    raise ThemeError(f"{text!r} is not a CSS colour.")


def build_theme(
    *,
    accent: object = None,
    base: object = None,
    colors: Mapping[str, object] | None = None,
    tokens: Mapping[str, Mapping[str, object]] | None = None,
    radius: str | None = None,
) -> Theme:
    """Combine the settings. `accent` and `base` win over `colors`, and single tokens over everything."""
    given = {name: value for name, value in (colors or {}).items() if value}
    if unknown := sorted(set(given) - {*COLORS, "base"}):
        raise ThemeError(f"{unknown[0]!r} is not one of the colours {', '.join((*COLORS, 'base'))}.")
    given.update({name: value for name, value in (("primary", accent), ("base", base)) if value})
    light: dict[str, str] = {}
    dark: dict[str, str] = {}
    page = WHITE
    if neutral := given.pop("base", None):
        hue = neutral_of(scale_of(neutral))
        page = shade(hue, 98)
        light[f"{PALETTE}background-default"] = hexadecimal(page)
        for name in ("default", "paper"):
            dark[f"{PALETTE}background-{name}"] = hexadecimal(shade(hue, 6))
        # On a page that is not white, Material UI's blue is a little too light.
        given.setdefault("primary", "blue")
    for name, value in given.items():
        scale = scale_of(value)
        for target, found in ((light, light_tokens(scale, page)), (dark, dark_tokens(scale))):
            target.update({f"{PALETTE}{name}-{part}": color for part, color in found.items()})
    single = tokens or {}
    if unknown := sorted(set(single) - {"light", "dark"}):
        raise ThemeError(f"TOKENS has the modes 'light' and 'dark', not {unknown[0]!r}.")
    return Theme(
        light={**light, **_clean_tokens(single.get("light"))},
        dark={**dark, **_clean_tokens(single.get("dark"))},
        radius=None if radius is None else _clean_length(radius),
    )


def _clean_tokens(tokens: Mapping[str, object] | None) -> dict[str, str]:
    return {_variable(name): css_color(value) for name, value in (tokens or {}).items()}


def _variable(name: str) -> str:
    """`background.default` as in Material UI's `palette`, or the name of a variable with its two dashes."""
    if not _TOKEN.match(name):
        raise ThemeError(f"{name!r} is not a token name.")
    if name.startswith("--"):
        return name
    return PALETTE + name.removeprefix("palette.").replace(".", "-")


def _clean_length(value: object) -> str:
    length = str(value).strip()
    if not _LENGTH.match(length):
        raise ThemeError(f"BORDER_RADIUS must be a length such as '0.5rem', not {length!r}.")
    return length


def render_css(theme: Theme) -> str:
    """The stylesheet for a theme. A token for one mode only keeps Material UI's value in the other."""

    def block(selector: str, declarations: Mapping[str, str]) -> str:
        body = "".join(f"{name}:{value};" for name, value in declarations.items())
        return f"{selector}{{{body}}}" if body else ""

    radius = {"--mui-shape-borderRadius": theme.radius} if theme.radius else {}
    return block(":root", radius) + block(":root:not(.dark)", theme.light) + block(":root.dark", theme.dark)


def css_version(css: str) -> str:
    """A short name for the content, so that browsers can cache it for ever."""
    return hashlib.sha256(css.encode()).hexdigest()[:12]
