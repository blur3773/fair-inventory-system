"""Веб-страницы товаров, получающие данные через Django ORM."""

from django.db.models import F, Q, Sum
from django.shortcuts import render
from django.views.generic import DetailView

from fairsite.utils import DataMixin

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


class ProductDetailView(DataMixin, DetailView):
    model = Product
    template_name = "products/detail.html"
    context_object_name = "product"
    pk_url_kwarg = "product_id"

    def get_queryset(self):
        return with_stock(super().get_queryset().select_related("seller"))

    def get_context_data(self, **kwargs):
        return self.get_mixin_context(
            super().get_context_data(**kwargs),
            title=f"Товар: {self.object.name}",
        )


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
