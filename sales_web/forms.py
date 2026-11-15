"""Фильтры и редактирование продаж с проверкой остатков."""

from django import forms
from django.db.models import Sum
from django.utils import timezone

from products.models import Product

from .models import Sale


class SaleFilterForm(forms.Form):
    q = forms.CharField(
        label="Поиск", required=False,
        widget=forms.TextInput(attrs={
            "class": "form-control", "placeholder": "Товар или продавец",
        }),
    )
    date = forms.DateField(
        label="Дата", required=False,
        widget=forms.DateInput(attrs={
            "type": "date", "class": "form-control",
        }),
    )
    product = forms.ModelChoiceField(
        label="Товар", queryset=Product.objects.all(), required=False,
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    status = forms.ChoiceField(
        label="Статус", required=False,
        choices=[("all", "Все"), *Sale.Status.choices],
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    sort = forms.ChoiceField(
        label="Сортировка", required=False,
        choices=[
            ("date_desc", "Новые"), ("date_asc", "Старые"),
            ("quantity", "По количеству"),
        ],
        widget=forms.Select(attrs={"class": "form-select"}),
    )


class SaleForm(forms.ModelForm):
    class Meta:
        model = Sale
        fields = ("product", "quantity", "sale_date")
        widgets = {
            "product": forms.Select(attrs={"class": "form-select"}),
            "quantity": forms.NumberInput(attrs={
                "class": "form-control", "min": 1,
            }),
            "sale_date": forms.DateInput(
                attrs={"class": "form-control", "type": "date"},
                format="%Y-%m-%d",
            ),
        }
        labels = {
            "product": "Товар", "quantity": "Количество",
            "sale_date": "Дата продажи",
        }

    def clean_sale_date(self):
        sale_date = self.cleaned_data["sale_date"]
        if sale_date > timezone.localdate():
            raise forms.ValidationError(
                "Дата продажи не может быть в будущем."
            )
        return sale_date

    def clean_quantity(self):
        quantity = self.cleaned_data["quantity"]
        if quantity < 1:
            raise forms.ValidationError("Количество должно быть больше нуля.")
        return quantity

    def clean(self):
        cleaned = super().clean()
        product = cleaned.get("product")
        quantity = cleaned.get("quantity")
        if product is None or quantity is None:
            return cleaned
        other_sales = Sale.objects.counted().filter(product=product)
        if self.instance.pk:
            other_sales = other_sales.exclude(pk=self.instance.pk)
        already_sold = other_sales.aggregate(
            total=Sum("quantity", default=0),
        )["total"]
        if quantity > product.total_quantity - already_sold:
            self.add_error("quantity", "Недостаточно товара на складе.")
        return cleaned

    def save(self, commit=True):
        sale = super().save(commit=False)
        sale.revenue = sale.product.unit_price * sale.quantity
        if commit:
            sale.save()
            self.save_m2m()
        return sale
