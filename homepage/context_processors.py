"""Общие данные для меню всех страниц."""

from products.models import Product


def site_context(request):
    return {
        "site_name": "Ярмарка",
        "product_count": Product.objects.count(),
    }
