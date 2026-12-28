"""The widgets of any form."""

import pytest
from django import forms
from django.contrib.admin import widgets as admin_widgets

from mui_admin.adapters.styling import style_widget


@pytest.mark.parametrize(
    ("widget", "expected"),
    [
        (forms.TextInput(), None),
        (forms.CheckboxInput(), None),
        (forms.TextInput({"class": "own"}), "own"),
        (admin_widgets.AdminTextInputWidget(), "vTextField"),
        (admin_widgets.FilteredSelectMultiple("x", False), None),
    ],
)
def test_ordinary_fields_need_no_class(widget, expected):
    style_widget(widget)
    assert widget.attrs.get("class") == expected


@pytest.mark.parametrize("widget", [forms.RadioSelect, forms.CheckboxSelectMultiple])
def test_choices_are_rows_of_labels(widget):
    field = widget(choices=[("a", "A"), ("b", "B")])
    style_widget(field)
    html = field.render("x", "a")
    assert html.count("<label") == 2
    assert 'class="choices' in html


def test_widgets_that_render_themselves_are_left_alone():
    widget = forms.Widget()  # Without a template
    style_widget(widget)
    assert widget.attrs == {}
