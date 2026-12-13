"""Одна политика доступа для списка, карточки и операций продаж."""

from .models import Sale


def accessible_sales(user, permission="view_sale"):
    sales = Sale.objects.all()
    if user.has_perm(f"sales_web.{permission}"):
        return sales
    return sales.filter(created_by=user)
