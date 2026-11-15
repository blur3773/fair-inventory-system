"""Веб-страницы продаж, получающие данные через Django ORM."""

from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Count, F, Q, Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from products.models import Seller

from .forms import SaleFilterForm, SaleForm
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
    form = SaleFilterForm(request.GET or None)
    sort = "date_desc"
    if form.is_valid():
        data = form.cleaned_data
        if data["status"] and data["status"] != "all":
            sales = sales.filter(status=data["status"])
        if data["q"]:
            sales = sales.filter(
                Q(product__name__icontains=data["q"])
                | Q(product__seller__name__icontains=data["q"])
            )
        if data["date"]:
            sales = sales.filter(sale_date=data["date"])
        if data["product"]:
            sales = sales.filter(product=data["product"])
        sort = data["sort"] or "date_desc"
    sales = sales.order_by(*SORT_FIELDS[sort])
    page = Paginator(sales, 10).get_page(request.GET.get("page"))
    params = request.GET.copy()
    params.pop("page", None)
    return render(request, "sales_web/list.html", {
        "sales": page, "page": page, "form": form,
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


def sale_create(request):
    form = SaleForm(request.POST if request.method == "POST" else None)
    if request.method == "POST":
        with transaction.atomic():
            if form.is_valid():
                sale = form.save()
                return redirect("sales_web:detail", sale_id=sale.pk)
    return render(request, "sales_web/form.html", {
        "form": form, "heading": "Новая продажа",
    })


def sale_update(request, sale_id):
    sale = get_object_or_404(Sale.objects.counted(), pk=sale_id)
    form = SaleForm(
        request.POST if request.method == "POST" else None,
        instance=sale,
    )
    if request.method == "POST":
        with transaction.atomic():
            if form.is_valid():
                form.save()
                return redirect("sales_web:detail", sale_id=sale.pk)
    return render(request, "sales_web/form.html", {
        "form": form, "heading": f"Изменить продажу №{sale.pk}",
    })


@require_POST
def sale_cancel(request, sale_id):
    sale = get_object_or_404(Sale, pk=sale_id)
    sale.cancel()
    return redirect("sales_web:detail", sale_id=sale.pk)


def statistics(request):
    active = Sale.objects.counted()
    summary = active.aggregate(
        sales_count=Count("id"), sold=Sum("quantity", default=0),
        revenue=Sum("revenue", default=0),
    )
    by_seller = Seller.objects.annotate(
        revenue=Sum(
            "products__sales__revenue",
            filter=~Q(products__sales__status="cancelled"), default=0,
        ),
    ).values("name", "revenue").order_by("-revenue", "name")
    return render(request, "sales_web/statistics.html", {
        "summary": summary, "by_seller": by_seller,
    })
