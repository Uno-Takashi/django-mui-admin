"""What frontend/build.mjs puts into the package."""

import json
import re
from importlib.resources import files
from pathlib import Path

import pytest

from mui_admin.adapters.icons import FALLBACK
from mui_admin.domain.icons import icon_key

PACKAGE = files("mui_admin")
STATIC = PACKAGE / "static/mui_admin"


def icons():
    return json.loads((PACKAGE / "data/icons.json").read_text(encoding="utf-8"))


def stylesheet():
    return (STATIC / "css/mui-admin.css").read_text(encoding="utf-8")


def test_stylesheet_has_the_rules_of_material_ui_and_the_theme():
    css = stylesheet()
    assert re.search(r"--mui-palette-primary-main:\s*#1976d2", css)
    assert "#changelist-form" in css
    # Classes and variables of components that the theme does not have would do nothing.
    assert not re.findall(r"\.Mui[A-Z-]", css)
    # A project's own stylesheet is in no layer, so it wins without `!important`.
    assert re.search(r"@layer ([a-z, ]+);", css)[1].replace(" ", "").split(",") == ["base", "mui", "admin"]


def test_every_variable_of_material_ui_has_a_value():
    css = stylesheet()
    used = set(re.findall(r"var\((--mui-[\w-]+)\)", css))
    assert used
    assert used <= set(re.findall(r"(--mui-[\w-]+):", css))


def test_stylesheet_only_refers_to_files_of_the_package():
    links = set(re.findall(r"url\(([^)]*)\)", stylesheet()))
    assert "../fonts/roboto-latin.woff2" in {link.strip("\"'") for link in links}
    for link in links:
        assert (STATIC / "css" / link.strip("\"'")).is_file(), link


def test_icons_are_drawings_and_nothing_else():
    found = icons()
    assert {"home", "expandmore", "shoppingcartoutlined", FALLBACK} <= found.keys()
    for name, svg in found.items():
        assert name == icon_key(name)
        assert set(re.findall(r"<(\w+)", svg)) <= {"path", "circle", "ellipse", "rect", "g"}, name
        assert not re.search(r"\b(?:style|class|on\w+|href)=", svg), name


@pytest.mark.parametrize(
    ("folder", "suffix", "pattern"),
    [
        (Path(str(PACKAGE)), "*.html", r'\{% icon "([^"]+)"'),
        (Path(str(PACKAGE)), "*.py", r'SearchResult\(.*"(\w+)"\)'),
    ],
)
def test_the_package_uses_only_icons_that_exist(folder, suffix, pattern):
    used = {name for path in folder.rglob(suffix) for name in re.findall(pattern, path.read_text("utf-8"))}
    assert used
    assert {name for name in used if icon_key(name) not in icons()} == set()


def test_scripts_do_not_refer_to_a_missing_source_map():
    assert "sourceMappingURL" not in (STATIC / "js/chart.umd.min.js").read_text(encoding="utf-8")
