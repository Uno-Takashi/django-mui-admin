"""Names of icons."""

import re

_SEPARATORS = re.compile(r"[\s_-]+")


def icon_key(name: str) -> str:
    """One spelling for `MenuBook`, `menu_book` and `menu-book`."""
    return _SEPARATORS.sub("", name).lower()
