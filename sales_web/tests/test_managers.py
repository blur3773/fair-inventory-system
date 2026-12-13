import pytest

from sales_web.models import Sale


@pytest.mark.parametrize("status,active,counted", [
    (Sale.Status.ACTIVE, True, True),
    (Sale.Status.CANCELLED, False, False),
    (Sale.Status.COMPLETED, False, True),
])
def test_status_querysets(sale_factory, status, active, counted):
    sale = sale_factory(status=status)
    assert Sale.objects.active().filter(pk=sale.pk).exists() is active
    assert Sale.objects.counted().filter(pk=sale.pk).exists() is counted
