
"""Продажи товаров ярмарки в Django ORM."""

from django.db import models

from products.models import Product


class Sale(models.Model):
    product = models.ForeignKey(
        Product, on_delete=models.PROTECT, related_name="sales",
        verbose_name="товар",
    )
    quantity = models.PositiveIntegerField("количество")
    sale_date = models.DateField("дата продажи")
    revenue = models.DecimalField(
        "выручка", max_digits=12, decimal_places=2,
    )
    is_cancelled = models.BooleanField("отменена", default=False)

    class Meta:
        verbose_name = "продажа"
        verbose_name_plural = "продажи"
        ordering = ("-sale_date", "-id")

    def __str__(self):
        return f"Продажа №{self.pk}: {self.product.name}"

    def cancel(self):
        if not self.is_cancelled:
            self.is_cancelled = True
            self.save(update_fields=["is_cancelled"])
