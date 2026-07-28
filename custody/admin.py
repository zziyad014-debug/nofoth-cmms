from django.contrib import admin

from .models import CustodyExpense, CustodyPeriod, MaintenanceInvoice


class ExpenseInline(admin.TabularInline):
    model = CustodyExpense
    extra = 0
    readonly_fields = ("voucher_number",)


@admin.register(CustodyPeriod)
class CustodyPeriodAdmin(admin.ModelAdmin):
    list_display = ("name", "amount", "status", "start_date", "end_date", "total_spent", "remaining")
    list_filter = ("status",)
    inlines = [ExpenseInline]


@admin.register(CustodyExpense)
class CustodyExpenseAdmin(admin.ModelAdmin):
    list_display = ("voucher_number", "custody_period", "site", "expense_type", "amount", "created_at")
    list_filter = ("expense_type", "site__region")
    readonly_fields = ("voucher_number",)


@admin.register(MaintenanceInvoice)
class MaintenanceInvoiceAdmin(admin.ModelAdmin):
    list_display = ("invoice_number", "billed_site", "amount", "issued_at")
    readonly_fields = ("invoice_number",)
