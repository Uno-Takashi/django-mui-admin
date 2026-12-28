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
# Browsers scale the label of a field in Material UI and draw smaller letters here.
TOLERATED = 0.01


def pictures(browser, name, mode):
    def answer(route):
        path = route.request.url.removeprefix(ADDRESS)
        route.fulfill(
            path=STATIC / path.removeprefix("/static/") if path.startswith("/static/") else PAGES / path[1:]
        )

    page = browser.new_page(viewport={"width": 900, "height": 900}, reduced_motion="reduce")
    page.route(f"{ADDRESS}/**", answer)
    page.goto(f"{ADDRESS}/{name}.html")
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


def difference(first, second):
    """The share of the pixels that look different."""
    assert first.size == second.size
    red, green, blue = ImageChops.difference(first, second).split()
    pixels = ImageChops.lighter(ImageChops.lighter(red, green), blue).histogram()
    return sum(pixels[VISIBLE:]) / sum(pixels)


@pytest.mark.parametrize("mode", ["light", "dark"])
def test_parts_look_like_those_of_material_ui(browser, mode):
    real, own = (pictures(browser, name, mode) for name in ("material-ui", "theme"))
    assert len(real) > 30
    assert real.keys() == own.keys()
    sizes = {name: (real[name].size, own[name].size) for name in real if real[name].size != own[name].size}
    assert sizes == {}
    shares = {name: difference(real[name], own[name]) for name in real}
    assert {name: round(share, 4) for name, share in shares.items() if share > TOLERATED} == {}
