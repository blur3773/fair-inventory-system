"""Проверка страниц на изолированной тестовой базе Django."""

from datetime import date, timedelta

import pytest
from django.contrib.auth import get_user_model
from django.test import Client
from django.urls import reverse
from django.utils import timezone

from db.orm_examples import query_examples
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


@pytest.fixture
def operator(db):
    return get_user_model().objects.create_user(
        "operator", password="test-password",
    )


def test_web_pages_and_missing_records(fair_data, operator):
    client = Client()
    client.force_login(operator)
    Sale.objects.filter(pk=1).update(created_by=operator)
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


def test_pr10_admin_slug_and_status(fair_data):
    assert fair_data.get_absolute_url().startswith("/products/product-")
    assert Client().get(fair_data.get_absolute_url()).status_code == 200
    user = get_user_model().objects.create_superuser(
        "teacher", "teacher@example.com", "test-password",
    )
    client = Client()
    client.force_login(user)
    for path in (
        "/admin/products/seller/", "/admin/products/product/",
        "/admin/sales_web/sale/",
    ):
        assert client.get(path).status_code == 200
    sale = Sale.objects.get(pk=1)
    assert Sale.objects.active().count() == 1
    sale.status = Sale.Status.COMPLETED
    sale.save(update_fields=["status"])
    assert Sale.objects.active().count() == 0
    assert Sale.objects.counted().count() == 1
    assert Client().get("/products/available/?quantity=32").status_code == 200


def test_pr9_orm_examples(fair_data):
    examples = query_examples()
    assert len(examples) == 15
    assert examples["13_sales_totals"]["revenue"] == 8100
    assert examples["15_first_page"].paginator.count == 1


def test_pr11_sale_create_edit_cancel(fair_data, operator):
    client = Client(enforce_csrf_checks=True)
    client.force_login(operator)
    assert client.get("/sales/new/").status_code == 200
    data = {
        "product": fair_data.pk, "quantity": 4,
        "sale_date": "2026-09-14",
    }
    assert client.post("/sales/new/", data).status_code == 403
    csrf = client.cookies["csrftoken"].value
    response = client.post("/sales/new/", data, HTTP_X_CSRFTOKEN=csrf)
    assert response.status_code == 302
    sale = Sale.objects.get(pk=2)
    assert sale.revenue == 1800
    assert Client().get("/products/available/?quantity=29").status_code == 200
    edit_url = reverse("sales_web:edit", args=[sale.pk])
    assert client.get(edit_url).status_code == 200
    data["quantity"] = 5
    response = client.post(
        edit_url, data,
        HTTP_X_CSRFTOKEN=csrf,
    )
    assert response.status_code == 302
    sale.refresh_from_db()
    assert sale.revenue == 2250
    cancel_url = reverse("sales_web:cancel", args=[sale.pk])
    assert client.get(cancel_url).status_code == 405
    assert client.post(cancel_url, HTTP_X_CSRFTOKEN=csrf).status_code == 302
    sale.refresh_from_db()
    assert sale.status == Sale.Status.CANCELLED
    assert client.get(edit_url).status_code == 404


def test_pr11_validation_and_filter_errors(fair_data, operator):
    client = Client()
    client.force_login(operator)
    assert "Обязательное поле" in client.post(
        "/sales/new/", {},
    ).content.decode()
    base = {"product": fair_data.pk, "sale_date": "2026-09-14"}
    assert "Недостаточно" in client.post(
        "/sales/new/", {**base, "quantity": 33},
    ).content.decode()
    assert Sale.objects.count() == 1
    assert "будущем" in client.post(
        "/sales/new/", {
            **base, "quantity": 1,
            "sale_date": (
                timezone.localdate() + timedelta(days=1)
            ).isoformat(),
        },
    ).content.decode()
    assert "больше нуля" in client.post(
        "/sales/new/", {**base, "quantity": 0},
    ).content.decode()
    response = client.get("/sales/?date=bad&status=wrong")
    assert response.status_code == 200
    assert "Введите правильную дату" in response.content.decode()
    assert client.get("/sales/?q=мёд&status=active").status_code == 200
