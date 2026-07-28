from django.contrib import admin

from .models import SparePart, StockMovement, TicketPartUsage


@admin.register(SparePart)
class SparePartAdmin(admin.ModelAdmin):
    list_display = ("name", "code", "site", "quantity_on_hand", "reorder_level", "unit_cost", "is_active")
    list_filter = ("is_active", "site")
    search_fields = ("name", "code")


@admin.register(StockMovement)
class StockMovementAdmin(admin.ModelAdmin):
    list_display = ("spare_part", "movement_type", "quantity", "ticket", "created_by", "created_at")
    list_filter = ("movement_type",)


@admin.register(TicketPartUsage)
class TicketPartUsageAdmin(admin.ModelAdmin):
    list_display = ("ticket", "spare_part", "quantity", "unit_cost_snapshot", "created_at")
