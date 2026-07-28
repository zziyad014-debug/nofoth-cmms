from django.contrib import admin

from .models import Ticket, TicketStatusHistory


class HistoryInline(admin.TabularInline):
    model = TicketStatusHistory
    extra = 0
    readonly_fields = ("old_status", "new_status", "changed_by", "note", "changed_at")
    can_delete = False


@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = ("reference_number", "site", "fault_type", "priority", "status", "assignee_display", "created_at")
    list_filter = ("status", "priority", "fault_type", "site__region")
    search_fields = ("reference_number", "description")
    inlines = [HistoryInline]
    readonly_fields = ("reference_number", "created_at", "updated_at")
