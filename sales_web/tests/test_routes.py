import pytest
from django.urls import resolve, reverse


@pytest.mark.parametrize("name,kwargs,path", [
    ("list", {}, "/sales/"), ("create", {}, "/sales/new/"),
    ("detail", {"sale_id": 9}, "/sales/9/"),
    ("edit", {"sale_id": 9}, "/sales/9/edit/"),
    ("cancel", {"sale_id": 9}, "/sales/9/cancel/"),
])
def test_routes(name, kwargs, path):
    url = reverse(f"sales_web:{name}", kwargs=kwargs)
    assert url == path
    assert resolve(url).view_name == f"sales_web:{name}"
