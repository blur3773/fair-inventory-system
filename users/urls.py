from django.contrib.auth import views as auth
from django.urls import path, reverse_lazy
from django.views.generic import TemplateView

from . import views

app_name = "users"
urlpatterns = [
    path("login/", views.UserLoginView.as_view(), name="login"),
    path("logout/", auth.LogoutView.as_view(), name="logout"),
    path("register/", views.RegisterView.as_view(), name="register"),
    path("registered/", TemplateView.as_view(
        template_name="users/message.html", extra_context={
            "title": "Регистрация завершена",
            "message": "Учётная запись создана. Теперь можно войти.",
        },
    ), name="registered"),
    path("profile/", views.ProfileView.as_view(), name="profile"),
    path("profile/<int:pk>/", views.ProfileView.as_view(),
         name="profile_detail"),
    path("profile/<int:pk>/edit/", views.ProfileUpdateView.as_view(),
         name="profile_edit"),
    path("password/change/", auth.PasswordChangeView.as_view(
        template_name="users/form.html",
        success_url=reverse_lazy("users:password_change_done"),
        extra_context={"title": "Изменить пароль"},
    ), name="password_change"),
    path("password/changed/", auth.PasswordChangeDoneView.as_view(
        template_name="users/message.html",
        extra_context={"title": "Пароль изменён"},
    ), name="password_change_done"),
    path("password/reset/", auth.PasswordResetView.as_view(
        template_name="users/form.html",
        email_template_name="users/reset_email.txt",
        subject_template_name="users/reset_subject.txt",
        success_url=reverse_lazy("users:password_reset_done"),
        extra_context={"title": "Восстановить пароль"},
    ), name="password_reset"),
    path("password/reset/sent/", auth.PasswordResetDoneView.as_view(
        template_name="users/message.html", extra_context={
            "title": "Запрос принят",
            "message": "Если адрес зарегистрирован, письмо сформировано.",
        },
    ), name="password_reset_done"),
    path("password/reset/<uidb64>/<token>/",
         auth.PasswordResetConfirmView.as_view(
             template_name="users/form.html",
             success_url=reverse_lazy("users:password_reset_complete"),
             extra_context={"title": "Новый пароль"},
         ), name="password_reset_confirm"),
    path("password/reset/complete/", auth.PasswordResetCompleteView.as_view(
        template_name="users/message.html",
        extra_context={"title": "Пароль восстановлен"},
    ), name="password_reset_complete"),
]
