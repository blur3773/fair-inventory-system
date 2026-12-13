"""Общие фикстуры ПР15. Все записи создаются только в тестовой базе."""

from decimal import Decimal

import pytest
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.management import call_command
from django.test import Client
from django.utils import timezone

from products.models import Product, Seller
from sales_web.models import Sale


@pytest.fixture
def account(db):
    return get_user_model().objects.create_user(
        username="alice", name="Анна", email="alice@example.com",
        password="Test-Password-8921",
    )


@pytest.fixture
def other_account(db):
    return get_user_model().objects.create_user(
        username="bob", name="Борис", email="bob@example.com",
        password="Test-Password-8921",
    )


@pytest.fixture
def authenticated_client(account):
    client = Client()
    client.force_login(account)
    return client


@pytest.fixture
def product(db):
    seller = Seller.objects.create(name="Продавец", contact="test@example.com")
    return Product.objects.create(
        name="Товар", seller=seller, stand="A-1",
        total_quantity=10, unit_price=Decimal("100.00"),
    )


@pytest.fixture
def sale_factory(product, account):
    def create(**kwargs):
        data = {
            "product": product, "quantity": 3, "revenue": Decimal("300.00"),
            "sale_date": timezone.localdate(), "created_by": account,
        }
        data.update(kwargs)
        return Sale.objects.create(**data)
    return create


@pytest.fixture
def sale(sale_factory):
    return sale_factory()


@pytest.fixture
def manager(other_account):
    call_command("setup_roles", verbosity=0)
    other_account.groups.add(Group.objects.get(name="Менеджеры продаж"))
    return other_account
