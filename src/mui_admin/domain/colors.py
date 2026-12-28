"""Colours as numbers: reading them, their contrast, and lighter or darker ones of the same hue."""

import colorsys
import math
import re
from functools import lru_cache
from typing import NamedTuple

from .errors import ThemeError

_HEX = re.compile(r"#([0-9a-f]{3}|[0-9a-f]{6})\Z", re.IGNORECASE)
_RGB = re.compile(r"(?:rgb\(\s*)?(\d{1,3})[ ,]+(\d{1,3})[ ,]+(\d{1,3})\s*\)?\Z")
NUMBER = r"(?:\d+(?:\.\d+)?|\.\d+)"
_HSL = re.compile(rf"hsl\(\s*({NUMBER})(?:deg)?[\s,]+({NUMBER})%[\s,]+({NUMBER})%\s*\)\Z")
_OKLCH = re.compile(rf"oklch\(\s*({NUMBER})(%?)\s+({NUMBER})(%?)\s+({NUMBER})(?:deg)?\s*\)\Z")


class Channels(NamedTuple):
    """Linear sRGB."""

    red: float
    green: float
    blue: float


class Hue(NamedTuple):
    """Chroma and hue of OKLCH: a colour without its lightness."""

    chroma: float
    angle: float


WHITE = Channels(1, 1, 1)


def _from_oklch(lightness: float, chroma: float, angle: float) -> Channels:
    a, b = chroma * math.cos(math.radians(angle)), chroma * math.sin(math.radians(angle))
    long = (lightness + 0.3963377774 * a + 0.2158037573 * b) ** 3
    medium = (lightness - 0.1055613458 * a - 0.0638541728 * b) ** 3
    short = (lightness - 0.0894841775 * a - 1.2914855480 * b) ** 3
    return Channels(
        4.0767416621 * long - 3.3077115913 * medium + 0.2309699292 * short,
        -1.2684380046 * long + 2.6097574011 * medium - 0.3413193965 * short,
        -0.0041960863 * long - 0.7034186147 * medium + 1.7076147010 * short,
    )


def _linear(channel: float) -> float:
    return channel / 12.92 if channel <= 0.04045 else ((channel + 0.055) / 1.055) ** 2.4


def channels_of(text: str) -> Channels:
    """A colour in hexadecimal, `rgb()`, `hsl()` or `oklch()` notation, or as `R G B`."""
    text = text.strip()
    if match := _OKLCH.match(text.replace("none", "0")):
        color = _from_oklch(
            float(match[1]) / (100 if match[2] else 1),
            float(match[3]) * (0.004 if match[4] else 1),
            float(match[5]),
        )
        # OKLCH has colours that sRGB cannot show.
        return Channels(*(min(max(value, 0.0), 1.0) for value in color))
    if match := _HEX.match(text):
        size = len(match[1]) // 3
        values = [int(match[1][i * size : (i + 1) * size] * (3 - size), 16) / 255 for i in range(3)]
    elif match := _RGB.match(text):
        values = [min(int(value), 255) / 255 for value in match.groups()]
    elif match := _HSL.match(text):
        hue, saturation, lightness = (float(value) for value in match.groups())
        values = list(colorsys.hls_to_rgb(hue / 360, min(lightness, 100) / 100, min(saturation, 100) / 100))
    else:
        raise ThemeError(f"{text!r} is not a colour to start from. Use '#0f766e', rgb(), hsl() or oklch().")
    return Channels(*(_linear(value) for value in values))


def hue_of(color: Channels) -> Hue:
    red, green, blue = (max(value, 0.0) for value in color)
    long = (0.4122214708 * red + 0.5363325363 * green + 0.0514459929 * blue) ** (1 / 3)
    medium = (0.2119034982 * red + 0.6806995451 * green + 0.1073969566 * blue) ** (1 / 3)
    short = (0.0883024619 * red + 0.2817188376 * green + 0.6299787005 * blue) ** (1 / 3)
    a = 1.9779984951 * long - 2.4285922050 * medium + 0.4505937099 * short
    b = 0.0259040371 * long + 0.7827717662 * medium - 0.8086757660 * short
    return Hue(math.hypot(a, b), math.degrees(math.atan2(b, a)) % 360)


def luminance(color: Channels) -> float:
    """Relative luminance (WCAG)."""
    return min(max(0.2126 * color.red + 0.7152 * color.green + 0.0722 * color.blue, 0.0), 1.0)


def contrast(one: Channels, other: Channels) -> float:
    light, dark = sorted((luminance(one), luminance(other)), reverse=True)
    return (light + 0.05) / (dark + 0.05)


def tone_of(color: Channels) -> float:
    """The lightness L* of CIELAB, from 0 to 100. It depends on the luminance alone."""
    value = luminance(color)
    return 903.3 * value if value <= 0.008856 else 116 * value ** (1 / 3) - 16


def hexadecimal(color: Channels) -> str:
    def encode(value: float) -> int:
        value = min(max(value, 0.0), 1.0)
        return round(255 * (12.92 * value if value <= 0.0031308 else 1.055 * value ** (1 / 2.4) - 0.055))

    return "#" + "".join(f"{encode(value):02x}" for value in color)


@lru_cache(maxsize=1024)
def shade(hue: Hue, tone: float) -> Channels:
    """The colour of this hue whose L* is `tone`, with as much of the chroma as sRGB can show there."""
    tone = min(max(tone, 0.0), 100.0)
    wanted = ((tone + 16) / 116) ** 3 if tone > 8 else tone / 903.3

    def at(chroma: float) -> Channels:
        low, high = 0.0, 1.1
        for _ in range(24):
            middle = (low + high) / 2
            if luminance(_from_oklch(middle, chroma, hue.angle)) < wanted:
                low = middle
            else:
                high = middle
        return _from_oklch(high, chroma, hue.angle)

    def fits(color: Channels) -> bool:
        return all(-0.0005 <= value <= 1.0005 for value in color)

    found = at(hue.chroma)
    if fits(found):
        return found
    low, high = 0.0, hue.chroma
    for _ in range(12):
        middle = (low + high) / 2
        low, high = (middle, high) if fits(at(middle)) else (low, middle)
    return at(low)
