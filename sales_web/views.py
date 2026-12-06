"""Веб-страницы продаж, получающие данные через Django ORM."""

from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Count, F, Q, Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST
from django.views.generic import CreateView, DetailView, ListView, UpdateView

from fairsite.utils import DataMixin
from products.models import Seller

from .forms import SaleFilterForm, SaleForm
from .models import Sale


SORT_FIELDS = {
    "date_desc": ("-sale_date", "-id"),
    "date_asc": ("sale_date", "id"),
    "quantity": ("-quantity", "-id"),
}


class SaleListView(DataMixin, ListView):
    model = Sale
    template_name = "sales_web/list.html"
    context_object_name = "sales"
    title_page = "Список продаж"
    ordering = ("-sale_date", "-id")
    allow_empty = True
    extra_context = {"page_description": "Поиск и фильтрация продаж ярмарки"}

    def get_queryset(self):
        sales = super().get_queryset().select_related(
            "product", "product__seller",
        ).annotate(
            product_name=F("product__name"),
            seller_name=F("product__seller__name"),
        )
        self.filter_form = SaleFilterForm(self.request.GET or None)
        if self.filter_form.is_valid():
            data = self.filter_form.cleaned_data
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
            sales = sales.order_by(
                *SORT_FIELDS[data["sort"] or "date_desc"]
            )
        return sales

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        return self.get_mixin_context(
            context, form=self.filter_form,
            active_count=Sale.objects.active().count(),
        )


class SaleDetailView(DataMixin, DetailView):
    model = Sale
    template_name = "sales_web/detail.html"
    context_object_name = "sale"
    pk_url_kwarg = "sale_id"

    def get_queryset(self):
        return super().get_queryset().select_related(
            "product", "product__seller", "created_by",
        ).annotate(
            product_name=F("product__name"),
            seller_name=F("product__seller__name"),
        )

    def get_context_data(self, **kwargs):
        return self.get_mixin_context(
            super().get_context_data(**kwargs),
            title=f"Продажа № {self.object.pk}",
        )


class SaleFormMixin(LoginRequiredMixin, DataMixin):
    model = Sale
    form_class = SaleForm
    template_name = "sales_web/form.html"

    def get_success_url(self):
        return reverse("sales_web:detail", kwargs={"sale_id": self.object.pk})


class SaleCreateView(SaleFormMixin, CreateView):
    title_page = "Новая продажа"

    def form_valid(self, form):
        # Автор назначается сервером, поле отсутствует в SaleForm.
        form.instance.created_by = self.request.user
        return super().form_valid(form)


class SaleUpdateView(SaleFormMixin, UpdateView):
    title_page = "Изменить продажу"
    pk_url_kwarg = "sale_id"

    def get_queryset(self):
        sales = super().get_queryset().counted()
        if not self.request.user.is_staff:
            sales = sales.filter(created_by=self.request.user)
        return sales


@require_POST
@login_required
def sale_cancel(request, sale_id):
    sales = Sale.objects.all()
    if not request.user.is_staff:
        sales = sales.filter(created_by=request.user)
    sale = get_object_or_404(sales, pk=sale_id)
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
