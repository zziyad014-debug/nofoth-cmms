from django.contrib import admin

from .models import PMLog, PMSchedule


class PMLogInline(admin.TabularInline):
    model = PMLog
    extra = 0


@admin.register(PMSchedule)
class PMScheduleAdmin(admin.ModelAdmin):
    list_display = ("title", "site", "category", "frequency_days", "next_due_date", "is_active")
    list_filter = ("category", "is_active", "site__region")
    search_fields = ("title",)
    inlines = [PMLogInline]


@admin.register(PMLog)
class PMLogAdmin(admin.ModelAdmin):
    list_display = ("schedule", "performed_at", "performed_by_text")
