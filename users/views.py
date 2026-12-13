from django.contrib.auth import views as auth_views
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.views.generic import CreateView, DetailView, UpdateView

from fairsite.utils import DataMixin

from .forms import LoginForm, ProfileForm, RegistrationForm
from .models import User


class UserLoginView(auth_views.LoginView):
    authentication_form = LoginForm


class RegisterView(DataMixin, CreateView):
    form_class = RegistrationForm
    template_name = "users/form.html"
    title_page = "Регистрация"
    success_url = reverse_lazy("users:registered")


class OwnProfileMixin(LoginRequiredMixin, DataMixin):
    model = User
    context_object_name = "profile"

    def get_queryset(self):
        return super().get_queryset().filter(pk=self.request.user.pk)

    def get_object(self, queryset=None):
        # /profile/ и /profile/<pk>/ используют одну серверную проверку.
        self.kwargs.setdefault("pk", self.request.user.pk)
        return super().get_object(queryset)


class ProfileView(OwnProfileMixin, DetailView):
    title_page = "Мой профиль"
    template_name = "users/profile.html"


class ProfileUpdateView(OwnProfileMixin, UpdateView):
    title_page = "Изменить профиль"
    form_class = ProfileForm
    template_name = "users/form.html"
    success_url = reverse_lazy("users:profile")
