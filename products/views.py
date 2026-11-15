"""Веб-страницы товаров, получающие данные через Django ORM."""

from django.db.models import F, Q, Sum
from django.shortcuts import get_object_or_404, render

from .models import Product


def with_stock(queryset):
    return queryset.annotate(
        sold=Sum(
            "sales__quantity", filter=~Q(sales__status="cancelled"),
            default=0,
        ),
    ).annotate(remaining=F("total_quantity") - F("sold"))


def product_list(request):
    products = with_stock(Product.objects.select_related("seller"))
    query = request.GET.get("q", "").strip()
    if query:
        products = products.filter(
            Q(name__icontains=query) | Q(seller__name__icontains=query)
        )
    products = products.order_by("name", "id")
    return render(request, "products/list.html", {
        "products": products, "query": query,
    })


def product_detail(request, product_id):
    product = get_object_or_404(
        with_stock(Product.objects.select_related("seller")), pk=product_id,
    )
    return render(request, "products/detail.html", {"product": product})


def product_detail_by_slug(request, slug):
    product = get_object_or_404(
        with_stock(Product.objects.select_related("seller")), slug=slug,
    )
    return render(request, "products/detail.html", {"product": product})


def available(request):
    raw = request.GET.get("quantity", "1")
    try:
        quantity = max(1, int(raw))
    except ValueError:
        quantity = 1
    products = with_stock(Product.objects.select_related("seller")).filter(
        remaining__gte=quantity
    ).order_by("name")
    return render(request, "products/available.html", {
        "products": products, "quantity": quantity,
    })

# Create your views here.
