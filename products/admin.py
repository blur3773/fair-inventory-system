
"""Управление продавцами и товарами через Django Admin."""

from django.contrib import admin

from sales_web.models import Sale

from .models import Product, Seller


class ProductInline(admin.TabularInline):
    model = Product
    extra = 0


class SaleInline(admin.TabularInline):
    model = Sale
    extra = 0


@admin.register(Seller)
class SellerAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "contact")
    search_fields = ("name", "contact")
    ordering = ("name",)
    inlines = (ProductInline,)


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        "id", "name", "seller", "stand", "total_quantity", "unit_price",
        "slug",
    )
    list_filter = ("seller", "stand")
    search_fields = ("name", "seller__name", "stand")
    ordering = ("name",)
    list_select_related = ("seller",)
    inlines = (SaleInline,)
