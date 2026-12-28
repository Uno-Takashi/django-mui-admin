import pytest
from django.apps import apps
from django.contrib import admin
from django.core import checks

from mui_admin.checks import check_installation, check_settings
from mui_admin.sites import MuiAdminSite


def ids(messages):
    return [message.id for message in messages]


def test_the_default_site_is_replaced():
    assert isinstance(admin.site, MuiAdminSite)
    assert apps.get_app_config("admin").default_site == "mui_admin.sites.MuiAdminSite"


def test_a_site_chosen_by_the_project_stays():
    config = apps.get_app_config("mui_admin")
    admin_config = apps.get_app_config("admin")
    before = admin_config.default_site
    try:
        admin_config.default_site = "shop.admin.OwnSite"
        config.ready()
        assert admin_config.default_site == "shop.admin.OwnSite"
    finally:
        admin_config.default_site = before


@pytest.mark.django_db
def test_the_example_project_has_no_problems():
    assert checks.run_checks() == []


def test_the_order_of_the_apps_is_checked(settings):
    settings.INSTALLED_APPS = ["django.contrib.admin", "mui_admin", *settings.INSTALLED_APPS[2:]]
    assert ids(check_installation(None)) == ["mui_admin.E002"]


def test_a_missing_admin_is_reported(settings):
    settings.INSTALLED_APPS = ["mui_admin", "django.contrib.contenttypes"]
    assert ids(check_installation(None)) == ["mui_admin.E001"]


def test_settings_are_checked(configure):
    configure(
        SITE_TITEL="typo",
        STYLE="neon",
        THEME="blue",
        FORMS={},
        SIDEBAR={"navigation": [{"items": [{"title": "x", "icon": "no-such-icon"}, {"icon": "person"}]}]},
        ACCOUNT={"navigation": [{"title": "y", "icon": "neither-this"}]},
    )
    assert ids(check_settings(None)) == [
        "mui_admin.W001",
        "mui_admin.E003",
        "mui_admin.W002",
        "mui_admin.W002",
    ]


def test_no_settings_are_fine():
    assert check_settings(None) == []


@pytest.mark.parametrize(
    ("theme", "expected"),
    [
        (None, []),
        ("dark", []),
        (lambda request: "dark", []),
        ("example.callbacks.theme", []),
        ("example.callbacks.missing", ["mui_admin.E003"]),
        (["dark"], ["mui_admin.E003"]),
    ],
)
def test_theme_may_be_a_function(configure, theme, expected):
    configure(THEME=theme)
    assert ids(check_settings(None)) == expected
