import pytest
from django.db.models.deletion import ProtectedError

from sales_web.models import Sale


def test_sale_relations_and_string(sale, account, product):
    assert sale.created_by == account
    assert sale.product == product
    assert product.sales.get() == sale
    assert account.fair_sales.get() == sale
    assert str(sale) == f"Продажа №{sale.pk}: Товар"
    with pytest.raises(ProtectedError):
        product.delete()


@pytest.mark.parametrize("status", [
    Sale.Status.CANCELLED, Sale.Status.COMPLETED,
])
def test_cancel_does_not_change_final_status(sale_factory, status):
    sale = sale_factory(status=status)
    sale.cancel()
    sale.refresh_from_db()
    assert sale.status == status


def test_cancel_keeps_record(sale):
    sale.cancel()
    sale.refresh_from_db()
    assert sale.status == Sale.Status.CANCELLED
