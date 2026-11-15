"""15 примеров ORM-запросов ПР9 для демонстрации в Django shell.

Вызов: from db.orm_examples import query_examples; query_examples()
"""

from django.core.paginator import Paginator
from django.db.models import Count, Q, Sum

from products.models import Product, Seller
from sales_web.models import Sale


def query_examples(query="мёд"):
    """Вернуть примеры по категориям методички, не меняя данные."""
    return {
        # 2 базовые выборки
        "01_all_sellers": Seller.objects.all(),
        "02_all_products": Product.objects.all(),
        # 4 условия, включая связь и exclude()
        "03_active_sales": Sale.objects.active(),
        "04_in_stock": Product.objects.filter(total_quantity__gt=0),
        "05_seller_sales": Sale.objects.filter(
            product__seller__name__icontains=query,
        ),
        "06_not_cancelled": Sale.objects.exclude(
            status=Sale.Status.CANCELLED,
        ),
        # 2 поиска
        "07_product_search": Product.objects.filter(name__icontains=query),
        "08_sale_search": Sale.objects.filter(
            Q(product__name__icontains=query)
            | Q(product__seller__name__icontains=query),
        ),
        # 2 сортировки
        "09_products_ordered": Product.objects.order_by("name", "id"),
        "10_sales_ordered": Sale.objects.order_by("-sale_date", "-id"),
        # 2 выборки связей
        "11_product_seller": Product.objects.select_related("seller"),
        "12_seller_products": Seller.objects.prefetch_related("products"),
        # 2 агрегирования / группировки
        "13_sales_totals": Sale.objects.counted().aggregate(
            count=Count("id"), revenue=Sum("revenue", default=0),
        ),
        "14_seller_totals": Seller.objects.annotate(
            sale_count=Count("products__sales"),
        ).values("name", "sale_count"),
        # 1 пагинация
        "15_first_page": Paginator(Sale.objects.order_by("id"), 10)
        .get_page(1),
    }
