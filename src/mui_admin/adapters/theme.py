"""The colours of a page, as the settings have them."""

from collections.abc import Callable, Mapping
from typing import Any

from django.core.exceptions import ImproperlyConfigured
from django.http import HttpRequest
from django.urls import NoReverseMatch, reverse

from ..domain.errors import ThemeError
from ..domain.theme import Theme, build_theme, css_version, render_css
from .settings import SETTINGS_NAME, get_config
from .values import RequestValues


def read_theme(settings_name: str, resolve: Callable[[Any], Any]) -> Theme:
    """The theme from the settings, of which `resolve` gives the values."""
    config = get_config(settings_name)

    def parts(setting: Any) -> dict[str, Any]:
        resolved: Mapping[str, Any] = resolve(setting) or {}
        return {name: resolve(part) for name, part in resolved.items()}

    return build_theme(
        accent=resolve(config["THEME_ACCENT"]),
        base=resolve(config["THEME_BASE"]),
        colors=parts(config["COLORS"]),
        tokens=parts(config["TOKENS"]),
        radius=resolve(config["BORDER_RADIUS"]),
    )


def theme_css(settings_name: str, values: RequestValues) -> str:
    """The stylesheet with the colours from the settings; empty if there are none."""
    try:
        return render_css(read_theme(settings_name, values.resolve))
    except ThemeError as error:
        raise ImproperlyConfigured(f"{settings_name}: {error}") from error


def page_look(settings_name: str, values: RequestValues) -> dict[str, Any]:
    """The part of the context that decides how a page looks."""
    css = theme_css(settings_name, values)
    return {
        "mui_theme_version": css_version(css) if css else None,
        "theme": values.resolve(get_config(settings_name)["THEME"]),
    }


def look_without_site(request: HttpRequest | None) -> dict[str, Any]:
    """The same for pages whose context no admin site has prepared, such as error pages."""
    if request is not None:
        return page_look(SETTINGS_NAME, RequestValues(request))
    return {"mui_theme_version": None, "theme": None}


def theme_url(request: HttpRequest | None, version: str | None) -> str | None:
    """The address of the stylesheet from `theme_css`. Only the theme's own site has one."""
    if not version:
        return None
    try:
        address = reverse("admin:mui_theme", current_app=getattr(request, "current_app", None))
    except NoReverseMatch:
        return None
    return f"{address}?v={version}"
