from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ("username", "get_full_name", "role", "site", "email", "is_active")
    list_filter = ("role", "site__region", "is_active")
    fieldsets = BaseUserAdmin.fieldsets + (
        ("بيانات النظام", {"fields": ("role", "site", "phone")}),
    )
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ("بيانات النظام", {"fields": ("role", "site", "phone", "email")}),
    )
