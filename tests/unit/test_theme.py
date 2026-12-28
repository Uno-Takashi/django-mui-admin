import hashlib
import re
import time

import pytest

from mui_admin.domain._palettes import PALETTES
from mui_admin.domain.colors import Hue, channels_of, hue_of, luminance, shade
from mui_admin.domain.errors import ThemeError
from mui_admin.domain.theme import build_theme, css_color, css_version, render_css


def contrast(first, second):
    a, b = (luminance(channels_of(color)) for color in (first, second))
    return (max(a, b) + 0.05) / (min(a, b) + 0.05)


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("#1e40af", "#1e40af"),
        ("oklch(62.3% 0.214 259.815)", "oklch(62.3% 0.214 259.815)"),
        ("rgb(1 2 3 / 50%)", "rgb(1 2 3 / 50%)"),
        ("168 85 247", "rgb(168 85 247)"),
        ("168, 85, 247", "rgb(168 85 247)"),
        ("var(--chart-1)", "var(--chart-1)"),
        (" rebeccapurple ", "rebeccapurple"),
    ],
)
def test_colours_are_accepted(value, expected):
    assert css_color(value) == expected


@pytest.mark.parametrize(
    "value",
    [
        "red;}body{display:none",
        "url(https://example.com)",
        "#12",
        "</style>",
        "",
        "expression(1)",
        "red;",
    ],
)
def test_anything_else_is_refused(value):
    with pytest.raises(ThemeError):
        css_color(value)


@pytest.mark.parametrize("start", ["hsl(", "oklch(", ""])
def test_a_long_text_is_refused_at_once(start):
    started = time.perf_counter()
    with pytest.raises(ThemeError):
        build_theme(**({"accent": start + "1" * 20_000} if start else {"radius": "1" * 20_000}))
    assert time.perf_counter() - started < 0.3


@pytest.mark.parametrize("value", ["hsl(.5 100% 50.5%)", "oklch(.6 0.2 29.)", "oklch(1.2.3 0 0)"])
def test_numbers_in_colours(value):
    if value.startswith("hsl"):
        assert build_theme(accent=value)
    else:
        with pytest.raises(ThemeError):
            build_theme(accent=value)


def test_no_settings_give_no_stylesheet():
    theme = build_theme()
    assert not theme
    assert render_css(theme) == ""


PALETTE = "--mui-palette-"
PAPER = {"light": "#ffffff", "dark": "#121212"}
COLORS = [*sorted(PALETTES), "#ffff00", "#000000", "#ffffff", "#767676", "rgb(255 0 255)", "hsl(60 100% 25%)"]
# sRGB cannot show these.
COLORS += ["oklch(50% 0.25 190)", "oklch(53% 0.37 200)"]


def on(text, color):
    """The colour that is seen where `text`, which may let some of `color` through, stands on it."""
    if not (match := re.fullmatch(r"rgba\(0, 0, 0, ([\d.]+)\)", text)):
        return text
    mixed = (round(int(color[i : i + 2], 16) * (1 - float(match[1]))) for i in (1, 3, 5))
    return "rgb({} {} {})".format(*mixed)


@pytest.mark.parametrize("base", [None, "blueGrey", "yellow", "#ff0000"])
@pytest.mark.parametrize("accent", COLORS)
def test_text_is_readable_whatever_the_colour(accent, base):
    theme = build_theme(accent=accent, base=base)
    for mode, tokens in (("light", theme.light), ("dark", theme.dark)):
        main, text = tokens[f"{PALETTE}primary-main"], tokens[f"{PALETTE}primary-contrastText"]
        assert contrast(on(text, main), main) >= 4.5
        assert contrast(main, tokens.get(f"{PALETTE}background-default", PAPER[mode])) >= 4.5
        # Under the pointer the colour behind the same text is another one.
        dark = tokens[f"{PALETTE}primary-dark"]
        assert contrast(on(text, dark), dark) >= 4.5


def test_blue_is_the_default_theme_of_material_ui():
    theme = build_theme(accent="blue")
    parts = ("main", "light", "dark", "contrastText")
    names = [f"{PALETTE}primary-{part}" for part in parts]
    assert list(theme.light) == list(theme.dark) == names
    assert list(theme.light.values()) == ["#1976d2", "#42a5f5", "#1565c0", "#fff"]
    assert list(theme.dark.values()) == ["#90caf9", "#e3f2fd", "#42a5f5", "rgba(0, 0, 0, 0.87)"]


@pytest.mark.parametrize("name", ["deepPurple", "deep_purple", "deep-purple", "Deep Purple"])
def test_names_of_colours_in_every_spelling(name):
    assert build_theme(accent=name) == build_theme(accent=PALETTES["deepPurple"])


def test_a_colour_that_is_dark_enough_stays_as_it_is():
    assert build_theme(accent="#0f766e").light[f"{PALETTE}primary-main"] == "#0f766e"
    pale = build_theme(accent="#5eead4").light[f"{PALETTE}primary-main"]
    assert abs(hue_of(channels_of(pale)).angle - hue_of(channels_of("#5eead4")).angle) < 3


def test_base_gives_pages_a_trace_of_a_colour():
    theme = build_theme(base="blueGrey")
    page = theme.light[f"{PALETTE}background-default"]
    assert 0 < hue_of(channels_of(page)).chroma < 0.02
    assert contrast(page, "#ffffff") < 1.1
    assert contrast(theme.dark[f"{PALETTE}background-paper"], "#000000") < 1.3
    both = build_theme(base="blueGrey", accent="red")
    assert both.light[f"{PALETTE}background-default"] == page


def test_own_colours():
    scale = build_theme(colors={"primary": {700: "10 20 30", "500": "#abcdef"}})
    assert scale.light[f"{PALETTE}primary-main"] == "#0a141e"
    theme = build_theme(colors={"primary": "#0f766e", "secondary": "#b45309"})
    assert theme.light[f"{PALETTE}primary-main"] == "#0f766e"
    assert theme.light[f"{PALETTE}secondary-main"] == "#b45309"
    # The name wins over the dictionary.
    assert build_theme(accent="teal", colors={"primary": "#b45309"}) == build_theme(accent="teal")


def test_grey_stays_grey():
    theme = build_theme(accent="#808080", base="#808080")
    for name, value in {**theme.light, **theme.dark}.items():
        if value.startswith("#"):
            assert hue_of(channels_of(value)).chroma < 0.002, name


def test_single_tokens_win():
    tokens = {
        "primary.main": "#111111",
        "palette.text.primary": "red",
        "--chart-1": "blue",
        "divider": "#eee",
    }
    theme = build_theme(accent="blue", tokens={"light": tokens})
    assert theme.light[f"{PALETTE}primary-main"] == "#111111"
    assert theme.light[f"{PALETTE}text-primary"] == "red"
    assert theme.light["--chart-1"] == "blue"
    assert theme.light[f"{PALETTE}divider"] == "#eee"
    assert theme.dark == build_theme(accent="blue").dark


@pytest.mark.parametrize("level", [0, 4, 10, 40, 50, 80, 98, 100])
def test_a_shade_has_the_same_luminance_for_every_hue(level):
    wanted = luminance(shade(Hue(0, 0), level))
    for angle in range(0, 360, 30):
        assert luminance(shade(Hue(0.2, angle), level)) == pytest.approx(wanted, abs=0.006)


def test_stylesheet():
    css = render_css(
        build_theme(
            tokens={"light": {"primary.main": "#111111"}, "dark": {"primary.main": "#eeeeee"}}, radius="0"
        )
    )
    assert css == (
        ":root{--mui-shape-borderRadius:0;}"
        ":root:not(.dark){--mui-palette-primary-main:#111111;}:root.dark{--mui-palette-primary-main:#eeeeee;}"
    )
    # The same in every process, because one may answer for the page and another one for the stylesheet.
    assert css_version(css) == hashlib.sha256(css.encode()).hexdigest()[:12]
    assert css_version(css) != css_version("")


@pytest.mark.parametrize(
    "settings",
    [
        {"accent": "bleu"},
        {"accent": "color(srgb 1 0 0)"},
        {"accent": "oklch(0.5.1 0.1 20)"},
        {"colors": {"primary": {"50": "#ffffff"}}},
        {"colors": {"tertiary": "#b45309"}},
        {"base": "nope"},
        {"radius": "1rem;}"},
        {"tokens": {"light": {"bad name": "red"}}},
        {"tokens": {"light": {"x{}": "red"}}},
        {"tokens": {"light": {"x\n": "red"}}},
    ],
)
def test_mistakes_are_reported(settings):
    with pytest.raises(ThemeError):
        build_theme(**settings)


@pytest.mark.parametrize(
    ("same", "expected"),
    [
        # Red, green and blue of sRGB, with the contrast that WCAG gives them on white
        (["#ff0000", "#f00", "rgb(255, 0, 0)", "hsl(0 100% 50%)", "oklch(62.8% 0.2577 29.23)"], 4.0),
        (["#00ff00", "#0F0", "0 255 0", "hsl(120deg, 100%, 50%)", "oklch(86.64% 0.2948 142.5)"], 1.37),
        (["#0000ff", "#00f", "hsl(240 100% 50%)", "oklch(45.2% 0.3132 264.05)"], 8.59),
        (["#000", "oklch(0 0 none)"], 21),
    ],
)
def test_colours_in_every_notation(same, expected):
    for color in same:
        assert contrast(color, "#ffffff") == pytest.approx(expected, abs=0.02), color


def test_shades_are_computed_once():
    settings = {"base": "#446688", "colors": {"primary": "#0f766e", "secondary": "#b45309"}}
    first = build_theme(**settings)
    before = shade.cache_info().misses
    assert build_theme(**settings) == first
    assert shade.cache_info().misses == before
