"""Регистрация и профиль без доступа к служебным полям пользователя."""

from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm

from .models import User


class EmailValidationMixin:
    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        users = User.objects.filter(email__iexact=email)
        if self.instance.pk:
            users = users.exclude(pk=self.instance.pk)
        if users.exists():
            raise forms.ValidationError("Этот адрес уже используется.")
        return email


class RegistrationForm(EmailValidationMixin, UserCreationForm):
    name = forms.CharField(label="Имя для отображения", max_length=150)
    email = forms.EmailField(label="Электронная почта", required=True)

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "name", "email", "password1", "password2")


class ProfileForm(EmailValidationMixin, forms.ModelForm):
    name = forms.CharField(label="Имя для отображения", max_length=150)
    email = forms.EmailField(label="Электронная почта", required=True)

    class Meta:
        model = User
        fields = ("name", "email")


class LoginForm(AuthenticationForm):
    username = forms.CharField(label="Логин", widget=forms.TextInput(
        attrs={"autofocus": True, "class": "form-control"},
    ))
    password = forms.CharField(label="Пароль", strip=False,
                               widget=forms.PasswordInput(
                                   attrs={"class": "form-control"},
                               ))
