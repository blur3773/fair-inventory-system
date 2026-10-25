"""Проверка веб-страниц ПР5–ПР7 на импортированной базе."""

import os

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "fairsite.settings")

import django  # noqa: E402
from django.test import Client  # noqa: E402

from db.import_json import main as import_json  # noqa: E402

django.setup()


def test_web_pages_and_missing_records():
    import_json()
    client = Client()
    for path in ("/", "/products/", "/products/1/", "/sales/",
                 "/sales/1/", "/sales/statistics/"):
        assert client.get(path).status_code == 200
    assert client.get("/products/999/").status_code == 404
    assert client.get("/sales/999/").status_code == 404


def test_stock_filter_and_statistics():
    import_json()
    client = Client()
    response = client.get("/products/available/?quantity=33")
    assert "Керамическая кружка" not in response.content.decode()
    assert "Мёд цветочный" not in response.content.decode()
    response = client.get("/sales/statistics/")
    assert "8100" in response.content.decode()
