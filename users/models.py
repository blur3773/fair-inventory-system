"""Пользователь ярмарки с сохранением прежней таблицы учётных записей."""

from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    id = models.AutoField(primary_key=True)
    name = models.CharField("имя для отображения", max_length=150, blank=True)

    class Meta:
        db_table = "auth_user"
        swappable = "AUTH_USER_MODEL"
        verbose_name = "пользователь"
        verbose_name_plural = "пользователи"

    def __str__(self):
        return self.name or self.first_name or self.username
