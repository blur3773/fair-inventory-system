"""Повторяемая настройка роли менеджера без создания паролей в коде."""

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = "Создать группу Менеджеры продаж и включить пользователя"

    def add_arguments(self, parser):
        parser.add_argument("--username")

    def handle(self, *args, **options):
        group, _ = Group.objects.get_or_create(name="Менеджеры продаж")
        permissions = Permission.objects.filter(
            content_type__app_label="sales_web", content_type__model="sale",
            codename__in=("view_sale", "change_sale", "cancel_sale"),
        )
        if permissions.count() != 3:
            raise CommandError("Сначала выполните manage.py migrate")
        group.permissions.add(*permissions)
        if options["username"]:
            user = get_user_model().objects.filter(
                username=options["username"],
            ).first()
            if user is None:
                raise CommandError("Пользователь не найден")
            user.groups.add(group)
        self.stdout.write(self.style.SUCCESS(
            "Группа Менеджеры продаж настроена",
        ))
