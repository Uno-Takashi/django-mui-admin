import datetime

import pytest
from django.utils.timezone import make_aware
from example.shop.models import Category, Customer, Order
from playwright.sync_api import expect


@pytest.fixture
def order(library):
    customer = Customer.objects.create(name="Hana Sato", email="hana@example.com", joined="2026-01-01")
    return Order.objects.create(
        number="2026-1", customer=customer, placed=make_aware(datetime.datetime(2026, 3, 1))
    )


@pytest.fixture
def categories(goto):
    for position, name in enumerate(["Home", "Kitchen", "Office", "Garden"]):
        Category.objects.create(name=name, position=position)
    return goto("shop/category/")


def names(page) -> list[str]:
    return page.locator("#result_list tbody th").all_text_contents()


def saved(page) -> list[str]:
    page.get_by_role("button", name="Save").click()
    expect(page.locator(".messagelist")).to_be_visible()
    return [category.name for category in Category.objects.all()]


def test_drag_a_row(categories):
    handles = categories.locator(".drag-handle")
    start, end = handles.nth(3).bounding_box(), handles.nth(0).bounding_box()
    categories.mouse.move(start["x"] + 5, start["y"] + 5)
    categories.mouse.down()
    categories.mouse.move(start["x"] + 5, end["y"] - 5, steps=8)
    categories.mouse.up()
    expected = ["Garden", "Home", "Kitchen", "Office"]
    assert names(categories) == expected
    assert saved(categories) == expected


def test_move_a_row_with_the_keyboard(categories):
    handle = categories.get_by_role("button", name="Move: Home")
    handle.press("ArrowDown")
    handle.press("ArrowDown")
    expect(handle).to_be_focused()
    expected = ["Kitchen", "Office", "Home", "Garden"]
    assert names(categories) == expected
    assert saved(categories) == expected


def test_an_action_asks_before_a_new_order_is_lost(categories):
    asked = []
    categories.on("dialog", lambda dialog: (asked.append(dialog.message), dialog.dismiss()))
    categories.get_by_role("button", name="Move: Home").press("ArrowDown")
    categories.locator(".action-select").first.check()
    categories.locator("select[name=action]").select_option("delete_selected")
    categories.get_by_role("button", name="Run").click()
    assert len(asked) == 1
    assert "unsaved changes" in asked[0]
    assert names(categories)[0] == "Kitchen"


def test_sections_of_a_row(goto, order):
    page = goto("shop/order/")
    button = page.get_by_role("button", name="Details: 2026-1")
    expect(page.get_by_text("Not sent yet.")).to_be_hidden()
    button.click()
    expect(page.get_by_text("Not sent yet.")).to_be_visible()
    button.click()
    expect(page.get_by_text("Not sent yet.")).to_be_hidden()


def test_filter_sheet(goto, order):
    page = goto("shop/order/")
    page.get_by_role("button", name="Filter").click()
    page.locator("#changelist-filter").get_by_role("link", name="Yes").click()
    expect(page.locator("#changelist .empty")).to_be_visible()


def test_menu_in_a_cell(goto, order):
    page = goto("shop/customer/")
    page.get_by_role("button", name="1 orders").click()
    page.get_by_role("link", name="2026-1").click()
    expect(page.get_by_role("heading", name="Change order")).to_be_visible()


def test_the_actions_of_a_row_fit_into_their_column(goto, order):
    page = goto("shop/order/")
    row = page.locator("#result_list tbody tr").first
    for name in ("Mark as paid", "Actions"):
        expect(row.get_by_role("button", name=name)).to_be_in_viewport(ratio=1)
