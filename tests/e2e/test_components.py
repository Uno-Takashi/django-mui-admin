import time

import pytest
from django.contrib.auth import get_user_model
from example.dashboard import dashboard
from example.shop import data
from playwright.sync_api import expect

BARS = "canvas => canvas.chart.getDatasetMeta(0).data.map(bar => [bar.x, bar.y, bar.width])"


@pytest.fixture
def page(goto, configure):
    configure(DASHBOARD_CALLBACK="example.dashboard.dashboard")
    data.fill()
    return goto()


def test_charts(page):
    bar = page.get_by_role("img", name="Revenue by week")
    line = page.get_by_role("img", name="Orders by week")
    expect(bar).to_have_attribute("data-drawn", "true")
    expect(line).to_have_attribute("data-drawn", "true")
    assert all(width <= 24 for *_, width in bar.evaluate(BARS))
    # Only a chart with several series explains its colours.
    legend = "canvas => canvas.chart.options.plugins.legend.display"
    assert (bar.evaluate(legend), line.evaluate(legend)) == (False, True)
    line.hover()
    page.wait_for_function("canvas => canvas.chart.tooltip.opacity", arg=line.element_handle())
    shown = line.evaluate("canvas => canvas.chart.tooltip.dataPoints.map(point => point.dataset.label)")
    assert shown == ["All orders", "Express"]


def test_charts_follow_the_colour_scheme(page):
    bar = page.get_by_role("img", name="Revenue by week")
    expect(bar).to_have_attribute("data-drawn", "true")
    color = "canvas => canvas.chart.data.datasets[0].backgroundColor"
    light = bar.evaluate(color)
    page.get_by_role("button", name="Colour scheme").click()
    page.get_by_role("menuitem", name="Dark").click()
    page.wait_for_function(
        "([canvas, light]) => canvas.chart.data.datasets[0].backgroundColor !== light",
        arg=[bar.element_handle(), light],
    )


def test_the_numbers_as_a_table(page):
    page.get_by_text("Show as a table").first.click()
    expect(page.get_by_role("table").first.get_by_role("columnheader", name="Revenue")).to_be_visible()


def test_chart_of_points_without_labels(page, configure, goto):
    points = {"datasets": [{"label": "Sold", "data": [{"x": "May", "y": 3}, {"x": "June", "y": 5}]}]}
    broken = {"labels": ["a", "b"], "datasets": [{"label": "x", "data": [float("nan"), 1]}]}
    configure(DASHBOARD_CALLBACK=lambda _, context: {**context, "revenue": broken, "orders": points})
    page = goto()
    for name in ("Revenue by week", "Orders by week"):
        expect(page.get_by_role("img", name=name)).to_have_attribute("data-drawn", "true")
    line = page.get_by_role("img", name="Orders by week")
    heights = line.evaluate("canvas => canvas.chart.getDatasetMeta(0).data.map(point => point.y)")
    assert len(heights) == 2
    assert heights[0] > heights[1]


def test_a_value_without_neighbours_is_a_point(page, configure, goto):
    line = {"labels": list("abcd"), "datasets": [{"label": "x", "data": [1, None, 2, 3]}]}
    configure(DASHBOARD_CALLBACK=lambda *args: {**dashboard(*args), "orders": line})
    line = goto().get_by_role("img", name="Orders by week")
    expect(line).to_have_attribute("data-drawn", "true")
    radius = "canvas => canvas.chart.getDatasetMeta(0).data.map(point => point.options.radius)"
    assert line.evaluate(radius)[0] > 0
    assert line.evaluate(radius)[2:] == [0, 0]


def test_a_chart_loads_only_the_letters_it_needs(page):
    expect(page.get_by_role("img", name="Orders by week")).to_have_attribute("data-drawn", "true")
    fonts = "performance.getEntriesByType('resource').filter(({ name }) => name.includes('roboto')).length"
    assert page.evaluate(fonts) == 1


def test_the_font_of_a_chart_arrives_late(watched, configure, goto):
    def answer(route):
        time.sleep(0.4)
        route.continue_()

    configure(DASHBOARD_CALLBACK="example.dashboard.dashboard")
    data.fill()
    watched.route("**/roboto-latin.*woff2", answer)
    watched.add_init_script("""
        new MutationObserver((_, observer) => {
            if (!document.querySelector('canvas[data-drawn]')) return;
            window.fontWasThere = document.fonts.check('12px Roboto', 'a');
            observer.disconnect();
        }).observe(document, { subtree: true, childList: true, attributes: true });
    """)
    page = goto()
    expect(page.get_by_role("img", name="Orders by week")).to_have_attribute("data-drawn", "true")
    assert page.evaluate("fontWasThere")


def test_a_stylesheet_that_arrives_late(watched, configure, goto):
    """Safari does not wait for it before it runs the script."""

    def answer(route):
        time.sleep(0.4)
        route.continue_()

    navigation = [{"items": [{"title": f"Page {number}", "link": f"/{number}/"} for number in range(60)]}]
    navigation[0]["items"].append({"title": "Start", "link": "/admin/"})
    configure(DASHBOARD_CALLBACK="example.dashboard.dashboard", SIDEBAR={"navigation": navigation})
    data.fill()
    watched.route("**/mui-admin*.css", answer)
    page = goto()
    line = page.get_by_role("img", name="Orders by week")
    expect(line).to_have_attribute("data-drawn", "true")
    look = """canvas => {
        const { ctx, width, data } = canvas.chart;
        return [ctx.font, width === canvas.clientWidth, data.datasets[0].borderColor];
    }"""
    font, is_as_wide, color = line.evaluate(look)
    assert "Roboto" in font
    assert is_as_wide
    assert color != "rgb(0, 0, 0)"
    expect(page.locator("#nav-sidebar").get_by_role("link", name="Start")).to_be_in_viewport()


def test_a_stylesheet_that_never_arrives(watched, configure, goto):
    configure(DASHBOARD_CALLBACK="example.dashboard.dashboard")
    data.fill()
    watched.route(
        "**/admin/",
        lambda route: route.fulfill(
            response=(answer := route.fetch()),
            body=answer.text().replace("</head>", '<link rel="stylesheet" href="/x.css" disabled></head>'),
        ),
    )
    page = goto()
    expect(page.locator("html[data-ready]")).to_have_count(1)
    expect(page.get_by_role("img", name="Orders by week")).to_have_attribute("data-drawn", "true")


RADIUS = "canvas => canvas.chart.getDatasetMeta(0).data.map(point => point.options.radius)"


@pytest.mark.parametrize(
    "dataset",
    [
        {"data": {"a": 1, "b": 2}},
        {"data": [{"x": "a", "sold": 1}, {"x": "b", "sold": 2}], "parsing": {"yAxisKey": "sold"}},
    ],
)
def test_a_line_without_gaps_has_no_points(page, configure, goto, dataset):
    configure(DASHBOARD_CALLBACK=lambda *args: {**dashboard(*args), "orders": {"datasets": [dataset]}})
    line = goto().get_by_role("img", name="Orders by week")
    expect(line).to_have_attribute("data-drawn", "true")
    assert line.evaluate(RADIUS) == [0, 0]


def test_own_options_for_the_points(page, configure, goto):
    options = {"elements": {"point": {"radius": 5}}}
    configure(DASHBOARD_CALLBACK=lambda *args: {**dashboard(*args), "from_zero": options})
    line = goto().get_by_role("img", name="Orders by week")
    expect(line).to_have_attribute("data-drawn", "true")
    assert set(line.evaluate(RADIUS)) == {5}
    assert line.evaluate("canvas => canvas.chart.getDatasetMeta(0).dataset.options.borderWidth") == 2


def test_bars_that_lie_have_their_labels(page, configure, goto):
    data = {
        "labels": ["Emma", "Persuasion"],
        "datasets": [{"label": "Sold", "data": [3, 4], "suffixYAxis": "kg"}],
    }
    options = {"indexAxis": "y"}
    configure(DASHBOARD_CALLBACK=lambda *args: {**dashboard(*args), "orders": data, "from_zero": options})
    page = goto()
    # The example has this chart as a line. The script reads the kind of the chart from the page.
    page.route(
        "**/admin/",
        lambda route: route.fulfill(
            response=(answer := route.fetch()),
            body=answer.text().replace('data-type="line"', 'data-type="bar"'),
        ),
    )
    page.reload()
    bars = page.get_by_role("img", name="Orders by week")
    expect(bars).to_have_attribute("data-drawn", "true")
    labels = "(canvas, axis) => canvas.chart.scales[axis].ticks.map((tick) => tick.label)"
    assert bars.evaluate(labels, "y") == ["Emma", "Persuasion"]
    assert bars.evaluate(labels, "x")[0] == "0 kg"


def test_own_options_keep_the_colours_of_the_theme(page, configure, goto):
    options = {
        "plugins": {"legend": {"position": "top"}, "title": {"display": True, "text": "x"}, "tooltip": False},
        "scales": {"y": {"grid": {"lineWidth": 2}}},
    }
    configure(DASHBOARD_CALLBACK=lambda *args: {**dashboard(*args), "from_zero": options})
    page = goto()
    line = page.get_by_role("img", name="Orders by week")
    expect(line).to_have_attribute("data-drawn", "true")
    quiet, border = (
        page.evaluate(
            """name => {
              const probe = document.body.appendChild(document.createElement('i'));
              probe.style.color = `var(${name})`;
              return getComputedStyle(probe).color;
            }""",
            name,
        )
        for name in ("--muted-foreground", "--border")
    )
    found = line.evaluate(
        """({ chart: { options: { plugins, scales } } }) => [
          plugins.legend.position, plugins.legend.labels.usePointStyle, plugins.legend.labels.color,
          plugins.title.color, scales.y.grid.color, scales.x.ticks.color,
        ]"""
    )
    assert found == ["top", True, quiet, quiet, border, quiet]


def test_pages_without_a_chart_load_no_chart_scripts(goto):
    page = goto("shop/order/report/")
    expect(page.get_by_role("progressbar", name="Orders")).to_be_visible()
    assert page.evaluate("typeof Chart") == "undefined"
    assert get_user_model().objects.exists()


def test_a_container_is_centred(page):
    page.set_viewport_size({"width": 1920, "height": 900})
    left, width, right = page.locator(".dashboard-section").evaluate(
        """section => {
          const box = section.appendChild(document.createElement('div'));
          box.className = 'container';
          const [outer, inner] = [section, box].map(element => element.getBoundingClientRect());
          return [inner.left - outer.left, inner.width, outer.right - inner.right];
        }"""
    )
    assert (left, width, right) == (120, 1200, 120)
