from django.contrib import admin

from .models import Contractor, Technician


@admin.register(Technician)
class TechnicianAdmin(admin.ModelAdmin):
    list_display = ("name", "specialty", "base_site", "phone", "is_active")
    list_filter = ("specialty", "is_active", "base_site__region")
    search_fields = ("name", "phone", "email")


@admin.register(Contractor)
class ContractorAdmin(admin.ModelAdmin):
    list_display = ("company_name", "specialty", "region", "phone", "is_active")
    list_filter = ("specialty", "region", "is_active")
    search_fields = ("company_name", "contact_person", "phone", "email")
