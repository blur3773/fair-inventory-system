"""Веб-страницы продаж, получающие данные через Django ORM."""

from datetime import date as date_type

from django.core.paginator import Paginator
from django.db.models import Count, F, Q, Sum
from django.shortcuts import get_object_or_404, render

from products.models import Seller

from .models import Sale


SORT_FIELDS = {
    "date_desc": ("-sale_date", "-id"),
    "date_asc": ("sale_date", "id"),
    "quantity": ("-quantity", "-id"),
}


def sale_list(request):
    sales = Sale.objects.select_related("product", "product__seller")
    sales = sales.annotate(
        product_name=F("product__name"),
        seller_name=F("product__seller__name"),
    )
    status = request.GET.get("status", "all")
    if status == "active":
        sales = sales.filter(is_cancelled=False)
    elif status == "cancelled":
        sales = sales.filter(is_cancelled=True)
    query = request.GET.get("q", "").strip()
    if query:
        sales = sales.filter(
            Q(product__name__icontains=query)
            | Q(product__seller__name__icontains=query)
        )
    sale_date = request.GET.get("date", "").strip()
    if sale_date:
        try:
            date_type.fromisoformat(sale_date)
        except ValueError:
            sale_date = ""
        else:
            sales = sales.filter(sale_date=sale_date)
    sort = request.GET.get("sort", "date_desc")
    if sort not in SORT_FIELDS:
        sort = "date_desc"
    sales = sales.order_by(*SORT_FIELDS[sort])
    page = Paginator(sales, 10).get_page(request.GET.get("page"))
    params = request.GET.copy()
    params.pop("page", None)
    return render(request, "sales_web/list.html", {
        "sales": page, "page": page, "status": status,
        "query": query, "date": sale_date, "sort": sort,
        "page_query": params.urlencode(),
    })


def sale_detail(request, sale_id):
    sale = get_object_or_404(
        Sale.objects.select_related("product", "product__seller")
        .annotate(
            product_name=F("product__name"),
            seller_name=F("product__seller__name"),
        ), pk=sale_id,
    )
    return render(request, "sales_web/detail.html", {"sale": sale})


def statistics(request):
    active = Sale.objects.filter(is_cancelled=False)
    summary = active.aggregate(
        sales_count=Count("id"), sold=Sum("quantity", default=0),
        revenue=Sum("revenue", default=0),
    )
    by_seller = Seller.objects.annotate(
        revenue=Sum(
            "products__sales__revenue",
            filter=Q(products__sales__is_cancelled=False), default=0,
        ),
    ).values("name", "revenue").order_by("-revenue", "name")
    return render(request, "sales_web/statistics.html", {
        "summary": summary, "by_seller": by_seller,
    })
