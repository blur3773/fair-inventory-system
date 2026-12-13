import re

import pytest
from django.contrib.auth import get_user_model
from django.core import mail
from django.test import Client
from django.urls import reverse


def test_registration_login_logout(db):
    client = Client()
    response = client.post(reverse("users:register"), {
        "username": "registered", "name": "Имя", "email": "new@example.com",
        "password1": "Test-Password-8921", "password2": "Test-Password-8921",
        "is_staff": True, "is_superuser": True,
    })
    assert response.url == reverse("users:registered")
    assert client.get(response.url).status_code == 200
    user = get_user_model().objects.get(username="registered")
    assert not user.is_staff and not user.is_superuser
    response = client.post(reverse("login"), {
        "username": "registered", "password": "Test-Password-8921",
    })
    assert response.status_code == 302
    assert "_auth_user_id" in client.session
    assert client.get(reverse("logout")).status_code == 405
    assert client.post(reverse("logout")).status_code == 302
    assert "_auth_user_id" not in client.session


def test_login_errors_and_safe_next(account, client):
    assert client.post(reverse("login"), {
        "username": account.username, "password": "wrong",
    }).status_code == 200
    assert "_auth_user_id" not in client.session
    response = client.post(reverse("login"), {
        "username": account.username, "password": "Test-Password-8921",
        "next": "https://example.com/",
    })
    assert response.url == reverse("sales_web:list")


def test_profile_owner_only(authenticated_client, account, other_account):
    response = authenticated_client.get(reverse("users:profile"))
    assert response.context["profile"] == account
    response = authenticated_client.post(reverse(
        "users:profile_edit", args=[account.pk],
    ), {"name": "Новое имя", "email": "changed@example.com",
        "username": "hacked", "is_staff": True})
    assert response.status_code == 302
    account.refresh_from_db()
    assert account.name == "Новое имя"
    assert account.email == "changed@example.com"
    assert account.username == "alice"
    assert not account.is_staff
    for name in ("profile_detail", "profile_edit"):
        url = reverse(f"users:{name}", args=[other_account.pk])
        assert authenticated_client.get(url).status_code == 404
        assert authenticated_client.post(url, {
            "name": "Изменено", "email": "hacked@example.com",
        }).status_code in (404, 405)
    other_account.refresh_from_db()
    assert other_account.name == "Борис"


@pytest.mark.parametrize("name", ["profile", "password_change"])
def test_private_user_pages_redirect(client, name):
    assert client.get(reverse(f"users:{name}")).status_code == 302


def test_password_change_keeps_session(authenticated_client, account):
    response = authenticated_client.post(reverse("users:password_change"), {
        "old_password": "Test-Password-8921",
        "new_password1": "Changed-Password-9123",
        "new_password2": "Changed-Password-9123",
    })
    assert response.url == reverse("users:password_change_done")
    account.refresh_from_db()
    assert account.check_password("Changed-Password-9123")
    assert "_auth_user_id" in authenticated_client.session


def test_password_reset_flow(account, client, settings):
    settings.EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
    response = client.post(reverse("users:password_reset"), {
        "email": account.email,
    })
    assert response.url == reverse("users:password_reset_done")
    assert len(mail.outbox) == 1
    url = re.search(r"http://testserver(/\S+)", mail.outbox[0].body).group(1)
    response = client.get(url, follow=True)
    assert response.context["validlink"]
    confirm_url = response.redirect_chain[-1][0]
    response = client.post(confirm_url, {
        "new_password1": "Reset-Password-9123",
        "new_password2": "Reset-Password-9123",
    })
    assert response.url == reverse("users:password_reset_complete")
    account.refresh_from_db()
    assert account.check_password("Reset-Password-9123")
    assert not client.get(url, follow=True).context["validlink"]


def test_reset_unknown_email_does_not_disclose_users(db, client, settings):
    settings.EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
    response = client.post(reverse("users:password_reset"), {
        "email": "unknown@example.com",
    })
    assert response.url == reverse("users:password_reset_done")
    assert not mail.outbox


def test_file_email_backend(account, client, settings, tmp_path):
    settings.EMAIL_BACKEND = "django.core.mail.backends.filebased.EmailBackend"
    settings.EMAIL_FILE_PATH = tmp_path
    client.post(reverse("users:password_reset"), {"email": account.email})
    files = list(tmp_path.iterdir())
    assert len(files) == 1
    assert "/accounts/password/reset/" in files[0].read_text()


def test_csrf_protects_profile(account):
    client = Client(enforce_csrf_checks=True)
    client.force_login(account)
    assert client.post(reverse("users:profile_edit", args=[account.pk]), {
        "name": "Изменено", "email": "changed@example.com",
    }).status_code == 403
