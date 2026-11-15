
"""Продажи товаров ярмарки в Django ORM."""

from django.db import models

from products.models import Product


class SaleQuerySet(models.QuerySet):
    def active(self):
        return self.filter(status=Sale.Status.ACTIVE)

    def counted(self):
        """Продажи, уменьшающие остаток и входящие в выручку."""
        return self.exclude(status=Sale.Status.CANCELLED)


class Sale(models.Model):
    class Status(models.TextChoices):
        ACTIVE = "active", "Активна"
        CANCELLED = "cancelled", "Отменена"
        COMPLETED = "completed", "Завершена"

    product = models.ForeignKey(
        Product, on_delete=models.PROTECT, related_name="sales",
        verbose_name="товар",
    )
    quantity = models.PositiveIntegerField("количество")
    sale_date = models.DateField("дата продажи")
    revenue = models.DecimalField(
        "выручка", max_digits=12, decimal_places=2,
    )
    status = models.CharField(
        "статус", max_length=12, choices=Status.choices,
        default=Status.ACTIVE,
    )

    objects = SaleQuerySet.as_manager()

    class Meta:
        verbose_name = "продажа"
        verbose_name_plural = "продажи"
        ordering = ("-sale_date", "-id")

    def __str__(self):
        return f"Продажа №{self.pk}: {self.product.name}"

    def cancel(self):
        if self.status != self.Status.CANCELLED:
            self.status = self.Status.CANCELLED
            self.save(update_fields=["status"])
