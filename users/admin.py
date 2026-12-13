from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from sales_web.models import Sale

from .models import User


class SaleInline(admin.TabularInline):
    model = Sale
    fk_name = "created_by"
    extra = 0
    fields = ("product", "quantity", "sale_date", "status")
    readonly_fields = fields
    can_delete = False
    show_change_link = True

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ("id", "username", "name", "email", "is_staff")
    search_fields = ("username", "name", "email")
    fieldsets = UserAdmin.fieldsets + (("Профиль", {"fields": ("name",)}),)
    add_fieldsets = UserAdmin.add_fieldsets + (
        ("Профиль", {"fields": ("name", "email")}),
    )
    inlines = (SaleInline,)
