from django.contrib.auth.models import AbstractUser


def test_custom_user_password(account):
    assert isinstance(account, AbstractUser)
    assert account.password != "Test-Password-8921"
    assert account.check_password("Test-Password-8921")
    assert not account.check_password("wrong")
    assert str(account) == "Анна"
