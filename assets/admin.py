from django.contrib import admin

from .models import Equipment


@admin.register(Equipment)
class EquipmentAdmin(admin.ModelAdmin):
    list_display = ("name", "asset_tag", "site", "category", "is_active")
    list_filter = ("category", "is_active", "site__region")
    search_fields = ("name", "asset_tag", "model_number")
