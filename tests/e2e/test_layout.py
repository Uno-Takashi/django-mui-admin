"""What only a browser can measure: sizes, places and colours in special situations."""

import pytest
from django.contrib import admin as django_admin
from django.contrib.auth.models import Group, Permission
from example.library.models import Author, Book, Genre
from playwright.sync_api import expect

HIDDEN = """() => {
  const field = document.activeElement.closest('.select2, .choices, label') ?? document.activeElement;
  const { left, top, width, height } = field.getBoundingClientRect();
  const x = Math.min(Math.max(left + width / 2, 0), innerWidth - 1);
  return [top + 1, top + height / 2, top + height - 1].every((y) =>
    document.elementFromPoint(x, y)?.closest('#header, .form-footer') && !field.closest('.form-footer'));
}"""


def style(locator, name: str, part: str | None = None) -> str:
    return locator.evaluate("(e, [name, part]) => getComputedStyle(e, part)[name]", [name, part])


def width_of_page(page) -> int:
    return page.evaluate("document.documentElement.scrollWidth")


@pytest.mark.parametrize("icon", [".date-icon", ".clock-icon"])
def test_calendar_and_clock_fit_on_a_phone(goto, library, icon):
    page = goto("auth/user/")
    page.set_viewport_size({"width": 390, "height": 700})
    page.locator("#result_list tbody th a").first.click()
    page.locator(icon).first.click()
    box = page.locator(".calendarbox:visible, .clockbox:visible").bounding_box()
    assert box["x"] >= 0
    assert box["x"] + box["width"] <= 390
    assert box["y"] >= 0
    assert box["y"] + box["height"] <= 700


@pytest.mark.parametrize("key", ["Tab", "Shift+Tab"])
def test_the_field_with_the_focus_is_not_covered(goto, superuser, key):
    page = goto(f"auth/user/{superuser.pk}/change/")
    first, last = "input[name=username]", "input[name=_save]"
    page.locator(first if key == "Tab" else last).focus()
    covered = []
    for _ in range(40):
        page.keyboard.press(key)
        if page.evaluate("document.activeElement.matches('body, input[name=_save], #header *')"):
            break
        if page.evaluate(HIDDEN):
            covered.append(page.evaluate("document.activeElement.outerHTML"))
    assert covered == []


def test_chosen_options_are_marked(goto, library, monkeypatch):
    monkeypatch.setattr(django_admin.site._registry[Group], "filter_horizontal", ())
    group = Group.objects.create(name="Clerks")
    group.permissions.set(Permission.objects.all()[:2])
    options = goto(f"auth/group/{group.pk}/change/").locator("select[name=permissions] option")
    assert style(options.nth(0), "backgroundColor") == style(options.nth(1), "backgroundColor")
    assert style(options.nth(0), "backgroundColor") != style(options.nth(2), "backgroundColor")


def test_a_message_with_a_section_has_a_heading(goto):
    alert = goto("shop/customer/").locator("[role=alert]").first
    assert alert.locator("strong").bounding_box()["width"] > 100
    assert alert.bounding_box()["height"] < 150


def test_labels_beside_all_kinds_of_fields(goto, library, monkeypatch):
    model_admin = django_admin.site._registry[Book]
    monkeypatch.setattr(model_admin, "compressed_fields", True, raising=False)
    page = goto(f"library/book/{library.pk}/change/")
    legends = page.locator(".form-row:not(.form-multiline) > fieldset.form-field:visible > legend")
    assert legends.count() > 0
    for legend in legends.all():
        control = legend.locator("xpath=following-sibling::*[1]")
        assert control.bounding_box()["x"] > legend.bounding_box()["x"] + 200
        assert style(legend, "fontSize") == "14px"


def test_long_words_do_not_widen_the_page(goto, library):
    word = "Donaudampfschifffahrtsgesellschaft" * 5
    author = Author.objects.create(name=word)
    Genre.objects.create(name=word)
    book = Book.objects.create(title=word, slug="long", author=author, price=1, published="2020-01-01")
    book.genres.set(Genre.objects.all())
    page = goto(f"library/author/{author.pk}/delete/")
    assert width_of_page(page) == 1280
    page.set_viewport_size({"width": 390, "height": 700})
    assert width_of_page(page) == 390
    page.goto(page.url.replace("delete", "change"))
    assert width_of_page(page) == 390


def test_fields_with_a_frame_around_them_show_errors(goto):
    page = goto("shop/product/add/")
    page.evaluate("document.querySelector('#product_form').noValidate = true")
    page.locator("input[name=_save]").last.click()
    expect(page.locator(".errornote")).to_be_visible()
    red = style(page.locator("input[name=name]"), "borderTopColor")
    assert style(page.locator(".affixes:has([name=price])"), "borderTopColor") == red
    page = goto("library/book/add/")
    page.evaluate("document.querySelector('#book_form').noValidate = true")
    page.locator("input[name=_save]").last.click()
    expect(page.locator(".errornote")).to_be_visible()
    assert style(page.locator("select[name=author] + .select2 .select2-selection"), "borderTopColor") == red


BASE_SITE = """{% extends "admin/base.html" %}
{% block branding %}
<div id="site-name"><a href="{% url 'admin:index' %}">Polls Administration</a></div>
{% if user.is_anonymous %}{% include "admin/color_theme_toggle.html" %}{% endif %}
{% endblock %}
{% block nav-global %}<a href="/help/">Help</a>{% endblock %}"""


@pytest.fixture
def base_site(settings, tmp_path):
    """The template from the tutorial of Django."""
    (tmp_path / "admin").mkdir()
    (tmp_path / "admin/base_site.html").write_text(BASE_SITE)
    settings.TEMPLATES = [
        {**options, "DIRS": [tmp_path, *options["DIRS"]], "APP_DIRS": True} for options in settings.TEMPLATES
    ]


def test_a_header_from_the_guide_of_django(base_site, goto, live_server):
    page = goto()
    header = style(page.locator("#header"), "color")
    for name in ("Polls Administration", "Help"):
        assert style(page.get_by_role("link", name=name), "color") == header
    page.context.clear_cookies()
    page.goto(f"{live_server.url}/admin/login/")
    expect(page.locator(".theme-menu")).to_have_count(1)
    page.get_by_role("button", name="Colour scheme").click()
    expect(page.get_by_role("menuitem", name="Dark")).to_be_visible()


@pytest.mark.parametrize("width", [390, 1280])
def test_a_related_object_can_be_read_in_a_table(goto, library, monkeypatch, width):
    class Books(django_admin.TabularInline):
        model = Book
        fk_name = "author"
        fields = ["translator", "price", "published", "format"]

    monkeypatch.setattr(django_admin.site._registry[Author], "inlines", [Books])
    page = goto("library/author/")
    page.set_viewport_size({"width": width, "height": 800})
    page.goto(page.url + f"{library.author_id}/change/")
    assert page.locator(".tabular select[name$=translator]").first.bounding_box()["width"] >= 100


def test_the_titles_of_rows_do_not_touch_the_edge(goto, library):
    page = goto(f"library/book/{library.pk}/change/")
    card = page.locator("#copies-group .card")
    title = card.locator("tbody .original > p").first
    heading = card.locator("h2").first
    assert title.bounding_box()["x"] == pytest.approx(heading.bounding_box()["x"], abs=1)


def test_a_long_heading_in_the_sidebar(goto):
    heading = goto().locator("#nav-sidebar h3", has_text="Authentication and Authorization")
    assert heading.bounding_box()["height"] <= 60
