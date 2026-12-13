import pytest

from users.forms import ProfileForm, RegistrationForm


@pytest.fixture
def registration_data():
    return {
        "username": "new_user", "name": "Новый пользователь",
        "email": "new@example.com", "password1": "Test-Password-8921",
        "password2": "Test-Password-8921",
    }


def test_registration_valid(db, registration_data):
    form = RegistrationForm(data=registration_data)
    assert form.is_valid(), form.errors
    user = form.save()
    assert user.check_password(registration_data["password1"])


@pytest.mark.parametrize("field,value,error", [
    ("username", "alice", "username"),
    ("email", "ALICE@example.com", "email"),
    ("email", "not-email", "email"),
    ("password2", "different", "password2"),
    ("name", "", "name"),
])
def test_invalid_registration(account, registration_data, field, value, error):
    registration_data[field] = value
    form = RegistrationForm(data=registration_data)
    assert not form.is_valid()
    assert error in form.errors


def test_profile_email_unique(account, other_account):
    form = ProfileForm(instance=account, data={
        "name": "Анна", "email": "BOB@example.com",
    })
    assert not form.is_valid()
    assert "email" in form.errors
