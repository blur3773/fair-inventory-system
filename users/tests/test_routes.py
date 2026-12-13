import pytest
from django.urls import resolve, reverse


@pytest.mark.parametrize("name", [
    "register", "registered", "profile", "login", "logout",
    "password_change", "password_change_done", "password_reset",
    "password_reset_done", "password_reset_complete",
])
def test_account_routes(name):
    url = reverse(f"users:{name}")
    assert url.startswith("/accounts/")
    # Старые глобальные имена входа/выхода сохранены для ПР13.
    assert resolve(url).url_name == name
