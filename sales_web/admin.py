
"""Настройка списка и фильтров продаж в Django Admin."""

from django.contrib import admin

from .models import Sale


@admin.register(Sale)
class SaleAdmin(admin.ModelAdmin):
    list_display = (
        "id", "product", "quantity", "sale_date", "revenue", "status",
        "created_by",
    )
    list_filter = ("status", "sale_date", "product")
    search_fields = ("product__name", "product__seller__name")
    ordering = ("-sale_date", "-id")
    list_select_related = ("product", "product__seller", "created_by")
