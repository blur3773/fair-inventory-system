"""Проверки поведения CBV ПР13 на изолированной базе."""

from datetime import date

import pytest
from django.contrib.auth import get_user_model
from django.test import Client
from django.urls import resolve
from django.views.generic import (
    CreateView, DetailView, ListView, TemplateView, UpdateView,
)

from products.models import Product, Seller
from sales_web.models import Sale


@pytest.fixture
def records(db):
    user = get_user_model().objects.create_user("seller")
    seller = Seller.objects.create(name="Продавец", contact="test@example.com")
    product = Product.objects.create(
        name="Тестовый товар", seller=seller, stand="A-1",
        total_quantity=100, unit_price=10,
    )
    Sale.objects.bulk_create([
        Sale(product=product, quantity=1, revenue=10,
             sale_date=date(2026, 9, 1), created_by=user)
        for _ in range(23)
    ])
    return user, product


def test_routes_use_cbv():
    for path, base in (
        ("/", TemplateView), ("/sales/", ListView),
        ("/sales/1/", DetailView), ("/sales/new/", CreateView),
        ("/sales/1/edit/", UpdateView), ("/products/1/", DetailView),
        ("/products/example/", DetailView),
    ):
        assert issubclass(resolve(path).func.view_class, base)


def test_pagination_filters_context_and_titles(records):
    client = Client()
    client.force_login(records[0])
    response = client.get(
        "/sales/?q=Тестовый&status=active&sort=date_asc&page=2",
    )
    assert response.status_code == 200
    assert len(response.context["sales"]) == 10
    assert response.context["page_obj"].number == 2
    assert response.context["paginator"].count == 23
    assert response.context["active_count"] == 23
    assert "status=active" in response.context["page_query"]
    assert "page=" not in response.context["page_query"]
    assert "Список продаж | Учёт товаров" in response.content.decode()
    assert client.get("/sales/?page=99").status_code == 404
    assert client.get("/sales/?page=wrong").status_code == 404
    response = client.get("/sales/?q=нет_такого_товара")
    assert response.status_code == 200
    assert not response.context["sales"]
    assert client.get("/sales/9999/").status_code == 404
    assert "Продажа № 1 |" in client.get("/sales/1/").content.decode()


def test_server_assigns_owner_and_preserves_it(records):
    user, product = records
    client = Client()
    assert client.get("/sales/new/").url.startswith("/accounts/login/")
    assert client.get("/accounts/login/").status_code == 200
    client.force_login(user)
    stranger = get_user_model().objects.create_user("stranger")
    data = {
        "product": product.pk, "quantity": 2, "sale_date": "2026-09-01",
        "created_by": stranger.pk,
    }
    assert client.post("/sales/new/", data).status_code == 302
    sale = Sale.objects.latest("pk")
    assert sale.created_by == user
    assert sale.revenue == 20
    assert client.post(f"/sales/{sale.pk}/edit/", data).status_code == 302
    sale.refresh_from_db()
    assert sale.created_by == user
    client.force_login(stranger)
    assert client.get(f"/sales/{sale.pk}/edit/").status_code == 404
    assert client.post(f"/sales/{sale.pk}/cancel/").status_code == 404
    assert client.get(f"/sales/{sale.pk}/cancel/").status_code == 405


def test_mixin_context_does_not_leak_between_pages(records):
    user, product = records
    client = Client()
    client.force_login(user)
    for path, title in (
        ("/sales/new/", "Новая продажа"),
        ("/sales/1/edit/", "Изменить продажу"),
        (product.get_absolute_url(), "Товар: Тестовый товар"),
        ("/", "Главная"), ("/sales/", "Список продаж"),
    ):
        response = client.get(path)
        assert response.status_code == 200
        assert response.context["title"] == title
