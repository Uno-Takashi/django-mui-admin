"""Material UI's palette from other colours: for each a main, a light and a dark one, and the text on it.

Text has a contrast of at least 4.5, on the colour itself and in the colour on a page.
"""

import re
from collections.abc import Mapping

from ._palettes import PALETTES
from .colors import WHITE, Channels, Hue, channels_of, contrast, hexadecimal, hue_of, shade, tone_of
from .errors import ThemeError

Tokens = dict[str, str]
Scale = Mapping[str, str]

READABLE = 4.5
_DARK_TEXT = ("rgba(0, 0, 0, 0.87)", 0.87)
_SCALES = {name.lower(): scale for name, scale in PALETTES.items()}
_NAME = re.compile(r"[a-z][a-z _-]*\Z", re.IGNORECASE)
# The steps that Material UI's own theme takes from a scale
_LIGHT_MAIN = ("700", "800", "900")
_DARK_HOVER = ("400", "300")


def scale_of(value: object) -> Scale:
    """A scale by its name, one of the project's own, or a single colour as step 700."""
    if isinstance(value, Mapping):
        scale = {str(step): str(text) for step, text in value.items()}
        if not any(step in scale for step in (*_LIGHT_MAIN, "600", "500")):
            raise ThemeError("A scale needs one of the steps 500, 600, 700, 800 and 900.")
        return scale
    text = str(value).strip()
    if not _NAME.match(text):
        return {"700": text}
    try:
        return _SCALES[re.sub(r"[ _-]", "", text).lower()]
    except KeyError:
        raise ThemeError(f"{text!r} is not a known colour. Known: {', '.join(sorted(PALETTES))}.") from None


def text_on(color: Channels) -> str:
    """White, Material UI's black, or a full black: the first one that is readable."""
    if contrast(color, WHITE) >= READABLE:
        return "#fff"
    text, alpha = _DARK_TEXT
    # Black that lets some of the colour through
    mixed = Channels(*(_mix(channel, alpha) for channel in color))
    return text if contrast(color, mixed) >= READABLE else "#000"


def _mix(channel: float, alpha: float) -> float:
    encoded = channel * 12.92 if channel <= 0.0031308 else 1.055 * max(channel, 0.0) ** (1 / 2.4) - 0.055
    encoded *= 1 - alpha
    return encoded / 12.92 if encoded <= 0.04045 else ((encoded + 0.055) / 1.055) ** 2.4


def _darkened(color: Channels, page: Channels) -> Channels:
    hue, tone = hue_of(color), min(tone_of(color), 50.0)
    while contrast(shade(hue, tone), page) < READABLE:
        tone -= 1
    return shade(hue, tone)


def _middle(scale: Scale) -> Channels:
    return channels_of(scale[next(step for step in ("500", "600", "700", "800", "900") if step in scale)])


def light_tokens(scale: Scale, page: Channels) -> Tokens:
    steps = [step for step in _LIGHT_MAIN if step in scale]
    main = next((step for step in steps if contrast(channels_of(scale[step]), page) >= READABLE), None)
    if main:
        color = channels_of(scale[main])
    else:
        known = next(step for step in ("900", "800", "700", "600", "500") if step in scale)
        color = _darkened(channels_of(scale[known]), page)
    after = steps[steps.index(main) + 1 :] if main else []
    dark = channels_of(scale[after[0]]) if after else shade(hue_of(color), tone_of(color) - 8)
    light = channels_of(scale["400"]) if "400" in scale else shade(hue_of(color), tone_of(color) + 18)
    return _tokens(color, light, dark)


def dark_tokens(scale: Scale) -> Tokens:
    hue = hue_of(_middle(scale))
    main = channels_of(scale["200"]) if "200" in scale else shade(hue, 80)
    light = channels_of(scale["50"]) if "50" in scale else shade(hue, 94)
    # The text on it stays the same under the pointer.
    black = Channels(0, 0, 0)
    hover = (channels_of(scale[step]) for step in _DARK_HOVER if step in scale)
    dark = next((color for color in hover if contrast(color, black) >= READABLE + 1), None)
    return _tokens(main, light, dark or shade(hue, 68))


def _tokens(main: Channels, light: Channels, dark: Channels) -> Tokens:
    return {
        "main": hexadecimal(main),
        "light": hexadecimal(light),
        "dark": hexadecimal(dark),
        "contrastText": text_on(main),
    }


def neutral_of(scale: Scale) -> Hue:
    """A trace of a colour, for pages and papers."""
    hue = hue_of(_middle(scale))
    return Hue(min(hue.chroma / 8, 0.015), hue.angle)
