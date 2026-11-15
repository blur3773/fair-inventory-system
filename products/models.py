
"""Продавцы и товары ярмарки в Django ORM."""

from uuid import uuid4

from django.db import models
from django.urls import reverse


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
    slug = models.SlugField(
        "адрес товара", max_length=170, unique=True, blank=True, null=True,
    )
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

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = f"product-{uuid4().hex[:12]}"
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("products:detail_slug", kwargs={"slug": self.slug})
