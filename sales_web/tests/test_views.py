import pytest
from django.contrib.auth import get_user_model
from django.test import Client
from django.urls import reverse

from sales_web.models import Sale


@pytest.mark.parametrize("name", [
    "list", "detail", "create", "edit", "cancel",
])
def test_anonymous_redirects(client, sale, name):
    kwargs = {} if name in ("list", "create") else {"sale_id": sale.pk}
    response = client.get(reverse(f"sales_web:{name}", kwargs=kwargs))
    assert response.status_code == 302
    assert response.url.startswith(reverse("login"))


def test_only_own_sales(
    authenticated_client, sale, sale_factory, other_account,
):
    foreign = sale_factory(created_by=other_account)
    response = authenticated_client.get(reverse("sales_web:list"))
    assert response.status_code == 200
    assert list(response.context["sales"]) == [sale]
    assert response.context["active_count"] == 1
    detail = reverse("sales_web:detail", args=[sale.pk])
    assert authenticated_client.get(detail).context["sale"] == sale
    for name in ("detail", "edit", "cancel"):
        url = reverse(f"sales_web:{name}", args=[foreign.pk])
        method = authenticated_client.post if name == "cancel" else (
            authenticated_client.get
        )
        assert method(url).status_code == 404
    foreign.refresh_from_db()
    assert foreign.status == Sale.Status.ACTIVE
    assert authenticated_client.post(reverse(
        "sales_web:edit", args=[foreign.pk],
    ), {"product": foreign.product_id, "quantity": 1,
        "sale_date": foreign.sale_date}).status_code == 404
    foreign.refresh_from_db()
    assert foreign.quantity == 3


def test_manager_permissions(manager, sale):
    client = Client()
    client.force_login(manager)
    assert not manager.is_staff
    for name in ("detail", "edit"):
        assert client.get(reverse(
            f"sales_web:{name}", args=[sale.pk],
        )).status_code == 200
    manager.groups.clear()
    # Новый объект пользователя не содержит кеш старых разрешений.
    manager = get_user_model().objects.get(pk=manager.pk)
    client.force_login(manager)
    assert client.get(reverse(
        "sales_web:detail", args=[sale.pk],
    )).status_code == 404


def test_edit_preserves_owner_and_record(authenticated_client, sale):
    count = Sale.objects.count()
    owner = sale.created_by_id
    response = authenticated_client.post(
        reverse("sales_web:edit", args=[sale.pk]), {
            "product": sale.product_id, "quantity": 5,
            "sale_date": sale.sale_date, "created_by": 9999,
        },
    )
    assert response.status_code == 302
    sale.refresh_from_db()
    assert sale.quantity == 5
    assert sale.revenue == 500
    assert sale.created_by_id == owner
    assert Sale.objects.count() == count


@pytest.mark.parametrize("status", [
    Sale.Status.CANCELLED, Sale.Status.COMPLETED,
])
def test_final_sales_cannot_cancel(authenticated_client, sale_factory, status):
    sale = sale_factory(status=status)
    response = authenticated_client.post(reverse(
        "sales_web:cancel", args=[sale.pk],
    ))
    assert response.status_code == 404
    sale.refresh_from_db()
    assert sale.status == status


def test_cancel_post_only(authenticated_client, sale):
    url = reverse("sales_web:cancel", args=[sale.pk])
    assert authenticated_client.get(url).status_code == 405
    sale.refresh_from_db()
    assert sale.status == Sale.Status.ACTIVE
    assert authenticated_client.post(url).status_code == 302
    sale.refresh_from_db()
    assert sale.status == Sale.Status.CANCELLED
