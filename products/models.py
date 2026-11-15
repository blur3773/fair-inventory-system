
"""Продавцы и товары ярмарки в Django ORM."""

from django.db import models


class Seller(models.Model):
    name = models.CharField("имя продавца", max_length=120)
    contact = models.CharField("контакт", max_length=200)

    class Meta:
        verbose_name = "продавец"
        verbose_name_plural = "продавцы"
        ordering = ("name",)

    def __str__(self):
        return self.name


class Product(models.Model):
    name = models.CharField("название", max_length=150)
    seller = models.ForeignKey(
        Seller, on_delete=models.PROTECT, related_name="products",
        verbose_name="продавец",
    )
    stand = models.CharField("стенд", max_length=80)
    total_quantity = models.PositiveIntegerField("исходное количество")
    unit_price = models.DecimalField(
        "цена за штуку", max_digits=10, decimal_places=2,
    )

    class Meta:
        verbose_name = "товар"
        verbose_name_plural = "товары"
        ordering = ("name",)

    def __str__(self):
        return self.name
