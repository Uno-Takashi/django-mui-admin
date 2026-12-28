"""The example project with the options of the theme turned on. `manage.py` uses it by default."""

from django.urls import reverse_lazy
from django.utils.translation import get_language_info

from .settings import *  # noqa: F403

LANGUAGES = [
    (code, get_language_info(code)["name"])
    for code in ("en", "es", "fr", "de", "pt-br", "it", "ru", "ja", "zh-hans", "zh-hant", "ko", "ar")
]

MUI_ADMIN = {
    "SITE_HEADER": "Bookshop",
    "SITE_TITLE": "Bookshop",
    "SITE_SUBHEADER": "Back office",
    "SITE_SYMBOL": "auto_stories",
    "SITE_DROPDOWN": [
        {"title": "Bookshop", "link": "/admin/", "icon": "auto_stories"},
        {"title": "Django", "link": "https://www.djangoproject.com/", "icon": "public"},
    ],
    "SHOW_LANGUAGES": True,
    "DASHBOARD_CALLBACK": "example.dashboard.dashboard",
    "COMMAND": {
        "search_models": True,
        "show_history": True,
        "search_callback": "example.callbacks.search",
    },
    "ENVIRONMENT": "example.callbacks.environment",
    "THEME_ACCENT": "indigo",
    "SIDEBAR": {
        "show_search": True,
        "show_all_applications": True,
        "navigation": [
            {
                "title": "Library",
                "items": [
                    {"title": "Home", "icon": "home", "link": reverse_lazy("admin:index")},
                    {
                        "title": "Books",
                        "icon": "menu_book",
                        "link": reverse_lazy("admin:library_book_changelist"),
                        "badge": "example.callbacks.book_count",
                    },
                    {
                        "title": "Authors",
                        "icon": "group",
                        "link": reverse_lazy("admin:library_author_changelist"),
                    },
                    {
                        "title": "Stock",
                        "icon": "local_library",
                        "items": [
                            {"title": "Copies", "link": reverse_lazy("admin:library_copy_changelist")},
                            {"title": "Loans", "link": reverse_lazy("admin:library_loan_changelist")},
                        ],
                    },
                ],
            },
            {
                "title": "Shop",
                "items": [
                    {
                        "title": "Orders",
                        "icon": "shopping_cart",
                        "link": reverse_lazy("admin:shop_order_changelist"),
                    },
                    {
                        "title": "Report",
                        "icon": "bar_chart",
                        "link": reverse_lazy("admin:shop_order_report"),
                    },
                    {
                        "title": "Products",
                        "icon": "inventory_2",
                        "link": reverse_lazy("admin:shop_product_changelist"),
                    },
                    {
                        "title": "Customers",
                        "icon": "contacts",
                        "link": reverse_lazy("admin:shop_customer_changelist"),
                    },
                ],
            },
            {
                "title": "Access",
                "collapsible": True,
                "separator": True,
                "items": [
                    {"title": "Users", "icon": "person", "link": reverse_lazy("admin:auth_user_changelist")},
                    {
                        "title": "Groups",
                        "icon": "groups",
                        "link": reverse_lazy("admin:auth_group_changelist"),
                        "permission": "auth.view_group",
                    },
                ],
            },
        ],
    },
    "TABS": [
        {
            "models": ["library.author", "library.genre"],
            "items": [
                {"title": "Authors", "link": reverse_lazy("admin:library_author_changelist")},
                {"title": "Genres", "link": reverse_lazy("admin:library_genre_changelist")},
            ],
        }
    ],
}
