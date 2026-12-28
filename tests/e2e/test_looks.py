"""Pictures of the theme's parts beside those of Material UI's components.

`frontend/mui/looks.mjs` writes the two pages.
"""

from io import BytesIO
from pathlib import Path

import pytest
from PIL import Image, ImageChops

import mui_admin

PAGES = Path(__file__).parent / "looks"
STATIC = Path(mui_admin.__file__).parent / "static"
ADDRESS = "http://looks.test"
# Differences of colour that nobody sees, such as those at the edges of letters
VISIBLE = 24
# What stands out from the background, however faint
SEEN = 8
TOLERATED = 0.003
# Fields of the browser itself, drawn with CSS: a little more differs at the edges of small letters and lines.
FIELDS = {
    "checkbox": 0.13,
    "radio": 0.04,
    "search": 0.08,
    "select": 0.07,
    "slider": 0.005,
    "text-area": 0.05,
    "text-field": 0.058,
    "text-field-error": 0.065,
}


def pictures(browser, name, mode, css=""):
    def answer(route):
        path = route.request.url.removeprefix(ADDRESS)
        route.fulfill(
            path=STATIC / path.removeprefix("/static/") if path.startswith("/static/") else PAGES / path[1:]
        )

    page = browser.new_page(viewport={"width": 900, "height": 900}, reduced_motion="reduce")
    page.route(f"{ADDRESS}/**", answer)
    page.goto(f"{ADDRESS}/{name}.html")
    # Both pages scroll a part to the same place. In Firefox the edges of letters depend on it.
    page.add_style_tag(content="html { scroll-padding: 0 !important; }" + css)
    if mode == "dark":
        page.evaluate("document.documentElement.classList.add('dark')")
    page.evaluate("document.fonts.ready.then(() => true)")
    found = {
        part.get_attribute("data-specimen"): Image.open(
            BytesIO(part.screenshot(animations="disabled"))
        ).convert("RGB")
        for part in page.locator("[data-specimen]").all()
    }
    page.close()
    return found


def different(first, second, least):
    """How many pixels differ by at least so much in one of the three colours."""
    red, green, blue = ImageChops.difference(first, second).split()
    return sum(ImageChops.lighter(ImageChops.lighter(red, green), blue).histogram()[least:])


def difference(real, own):
    """The share of what the real picture shows that looks different. Empty space does not count."""
    empty = Image.new("RGB", real.size, real.getpixel((0, 0)))
    return different(real, own, VISIBLE) / different(real, empty, SEEN)


def too_different(real, own):
    shares = {name: difference(real[name], own[name]) for name in real if real[name].size == own[name].size}
    return {name: round(share, 4) for name, share in shares.items() if share > FIELDS.get(name, TOLERATED)}


@pytest.mark.parametrize("mode", ["light", "dark"])
def test_parts_look_like_those_of_material_ui(browser, mode):
    real, own = (pictures(browser, name, mode) for name in ("material-ui", "theme"))
    assert len(real) > 30
    assert real.keys() == own.keys()
    sizes = {name: (real[name].size, own[name].size) for name in real if real[name].size != own[name].size}
    assert sizes == {}
    assert too_different(real, own) == {}


def test_the_comparison_notices_small_faults(browser):
    real = pictures(browser, "material-ui", "light")
    faults = {
        "input { visibility: hidden }": {"checkbox", "radio", "switch", "slider", "search"},
        ".icon { visibility: hidden }": {
            "button-icon",
            "icon-button",
            "alert-info",
            "menu",
            "drawer",
            "app-bar",
        },
        "* { border-radius: 0 !important }": {
            "button-contained",
            "button-outlined",
            "chip",
            "card",
            "avatar",
        },
        "* { color: transparent !important }": {
            "tabs",
            "table",
            "dialog",
            "pagination",
            "breadcrumbs",
            "select",
        },
    }
    for css, expected in faults.items():
        found = too_different(real, pictures(browser, "theme", "light", css=css))
        assert expected - found.keys() == set(), css
