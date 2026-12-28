"""Names of colours and buttons in options and settings, and how the theme writes them."""

from collections.abc import Mapping
from typing import NamedTuple

TONES = {
    "success": "success",
    "info": "info",
    "warning": "warning",
    "danger": "danger",
    "destructive": "danger",
    "error": "danger",
    "primary": "primary",
    "secondary": "secondary",
    "default": "default",
    "outline": "outline",
}
DEFAULT_TONE = "default"

# For buttons, where the default is one with a frame.
BUTTONS = {**TONES, "default": "outline", "ghost": "ghost", "link": "link"}
SIZES = {
    "sm": "small",
    "small": "small",
    "lg": "large",
    "large": "large",
    "icon": "icon-button",
    "icon-sm": "icon-button small",
    "icon-lg": "icon-button large",
}


class Look(NamedTuple):
    """Classes for the shape of an element, and `data-variant` for its colour."""

    css_class: str = ""
    variant: str = ""


def tone(name: str | None) -> str:
    return TONES.get(str(name).lower(), DEFAULT_TONE) if name else DEFAULT_TONE


def label_look(name: str | None) -> Look:
    found = tone(name)
    return Look("chip", "" if found == DEFAULT_TONE else found)


def button_variant(name: str | None) -> str:
    return BUTTONS.get(str(name).lower(), "primary")


# Material UI's variants. Without a class a button is a contained one, in the first colour.
_SHAPES = {"outline": "outlined", "ghost": "text", "link": "link", "primary": ""}


def button_look(name: str | None, size: str | None = None) -> Look:
    variant = button_variant(name)
    shape, extent = _SHAPES.get(variant, ""), SIZES.get(str(size), "")
    if "icon-button" in extent:
        shape = ""
    return Look(
        " ".join(part for part in (shape, extent) if part),
        "" if variant in _SHAPES else variant,
    )


def label_tone(value: object, label: object) -> str:
    """The tone for `value`, given the `label` argument of the display decorator.

    A mapping gives a tone per value, a string gives one tone for all, and `True` means the default.
    """
    if isinstance(label, Mapping):
        return tone(label.get(value))
    if isinstance(label, str):
        return tone(label)
    return DEFAULT_TONE
