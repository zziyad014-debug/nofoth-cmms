from django.contrib import admin

from .models import Region, Site


@admin.register(Region)
class RegionAdmin(admin.ModelAdmin):
    list_display = ("name", "branch_count", "notes")
    search_fields = ("name",)


@admin.register(Site)
class SiteAdmin(admin.ModelAdmin):
    list_display = ("name", "code", "region", "kind", "is_cost_center", "is_active")
    list_filter = ("region", "kind", "is_active")
    search_fields = ("name", "code")
