"""Проверка страниц на изолированной тестовой базе Django."""

from datetime import date

import pytest
from django.test import Client

from products.models import Product, Seller
from sales_web.models import Sale


@pytest.fixture
def fair_data(db):
    seller = Seller.objects.create(
        id=1, name="ИП Иванов", contact="ivanov@example.com",
    )
    product = Product.objects.create(
        id=1, name="Мёд цветочный", seller=seller,
        stand="Стенд A-12", total_quantity=50, unit_price=450,
    )
    Sale.objects.create(
        id=1, product=product, quantity=18,
        sale_date=date(2026, 9, 13), revenue=8100,
    )
    return product


def test_web_pages_and_missing_records(fair_data):
    client = Client()
    for path in ("/", "/products/", "/products/1/", "/sales/",
                 "/sales/1/", "/sales/statistics/"):
        assert client.get(path).status_code == 200
    assert client.get("/products/999/").status_code == 404
    assert client.get("/sales/999/").status_code == 404


def test_stock_filter_and_statistics(fair_data):
    client = Client()
    response = client.get("/products/available/?quantity=33")
    assert "Мёд цветочный" not in response.content.decode()
    response = client.get("/products/available/?quantity=32")
    assert "Мёд цветочный" in response.content.decode()
    response = client.get("/sales/statistics/")
    assert "8100" in response.content.decode()
