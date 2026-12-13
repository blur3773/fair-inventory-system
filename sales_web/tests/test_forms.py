from datetime import timedelta

import pytest
from django.utils import timezone

from products.views import with_stock
from products.models import Product
from sales_web.forms import SaleForm


@pytest.mark.parametrize("quantity", [0, -1, 11])
def test_invalid_quantity(product, quantity):
    form = SaleForm(data={
        "product": product.pk, "quantity": quantity,
        "sale_date": timezone.localdate(),
    })
    assert not form.is_valid()
    assert "quantity" in form.errors


def test_future_date(product):
    form = SaleForm(data={
        "product": product.pk, "quantity": 1,
        "sale_date": timezone.localdate() + timedelta(days=1),
    })
    assert not form.is_valid()
    assert "sale_date" in form.errors


def test_stock_conflict_cancel_and_edit(sale):
    data = {"product": sale.product_id, "quantity": 10,
            "sale_date": sale.sale_date}
    assert not SaleForm(data=data).is_valid()
    # При изменении собственные 3 штуки не считаются второй раз.
    assert SaleForm(data=data, instance=sale).is_valid()
    sale.cancel()
    assert SaleForm(data=data).is_valid()
    assert with_stock(Product.objects.all()).get().remaining == 10


def test_server_revenue(product):
    form = SaleForm(data={
        "product": product.pk, "quantity": 2,
        "sale_date": timezone.localdate(), "revenue": 1,
    })
    assert form.is_valid(), form.errors
    assert form.save().revenue == 200
