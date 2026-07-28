from decimal import Decimal

from django.conf import settings
from django.db import models
from django.urls import reverse
from django.utils import timezone


class CustodyPeriod(models.Model):
    """دورة عهدة نقدية لقسم الصيانة (مبلغ ثابت يتجدد دوريًا، افتراضيًا 10,000 ريال)."""

    class Status(models.TextChoices):
        OPEN = "OPEN", "مفتوحة"
        CLOSED = "CLOSED", "مغلقة"

    name = models.CharField("اسم/رقم العهدة", max_length=100)
    amount = models.DecimalField(
        "قيمة العهدة (ريال)", max_digits=10, decimal_places=2,
        default=Decimal(settings.DEFAULT_CUSTODY_AMOUNT) if hasattr(settings, "DEFAULT_CUSTODY_AMOUNT") else Decimal("10000"),
    )
    start_date = models.DateField("تاريخ البدء", default=timezone.now)
    end_date = models.DateField("تاريخ الإغلاق", null=True, blank=True)
    status = models.CharField("الحالة", max_length=10, choices=Status.choices, default=Status.OPEN)
    opened_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="custody_periods_opened",
    )
    notes = models.TextField("ملاحظات", blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "دورة عهدة"
        verbose_name_plural = "دورات العهدة"
        ordering = ["-start_date"]

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("custody:period_detail", args=[self.pk])

    @property
    def total_spent(self):
        return self.expenses.aggregate(total=models.Sum("amount"))["total"] or Decimal("0")

    @property
    def remaining(self):
        return self.amount - self.total_spent


class CustodyExpense(models.Model):
    """عملية صرف من العهدة الدورية - قد ترتبط بتذكرة صيانة محددة."""

    class ExpenseType(models.TextChoices):
        PARTS = "PARTS", "قطع غيار"
        CONTRACTOR_FEES = "CONTRACTOR_FEES", "أجور مقاولين"
        EMERGENCY = "EMERGENCY", "صيانة طارئة"
        PREVENTIVE = "PREVENTIVE", "صيانة وقائية"
        OTHER = "OTHER", "أخرى"

    voucher_number = models.CharField("رقم السند", max_length=30, unique=True, blank=True, editable=False)
    custody_period = models.ForeignKey(CustodyPeriod, on_delete=models.PROTECT, related_name="expenses")
    ticket = models.ForeignKey(
        "tickets.Ticket", on_delete=models.SET_NULL, null=True, blank=True, related_name="custody_expenses",
    )
    site = models.ForeignKey("locations.Site", on_delete=models.PROTECT, related_name="custody_expenses")
    expense_type = models.CharField("نوع الصرف", max_length=20, choices=ExpenseType.choices)
    amount = models.DecimalField("المبلغ (ريال)", max_digits=10, decimal_places=2)
    description = models.TextField("البيان / الوصف", blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "سند صرف عهدة"
        verbose_name_plural = "سندات صرف العهدة"
        ordering = ["-created_at"]

    def __str__(self):
        return self.voucher_number or f"سند #{self.pk}"

    def save(self, *args, **kwargs):
        is_new = self.pk is None
        super().save(*args, **kwargs)
        if is_new and not self.voucher_number:
            self.voucher_number = f"CV-{self.created_at.year}-{self.pk:06d}"
            super().save(update_fields=["voucher_number"])

    def get_absolute_url(self):
        return reverse("custody:expense_print", args=[self.pk])


class MaintenanceInvoice(models.Model):
    """فاتورة صيانة منفصلة يمكن توجيهها وطباعتها لفرع أو قسم معيّن."""

    invoice_number = models.CharField("رقم الفاتورة", max_length=30, unique=True, blank=True, editable=False)
    ticket = models.ForeignKey(
        "tickets.Ticket", on_delete=models.SET_NULL, null=True, blank=True, related_name="invoices",
    )
    billed_site = models.ForeignKey("locations.Site", on_delete=models.PROTECT, related_name="maintenance_invoices")
    amount = models.DecimalField("المبلغ (ريال)", max_digits=10, decimal_places=2)
    description = models.TextField("البيان", blank=True)
    issued_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    issued_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "فاتورة صيانة"
        verbose_name_plural = "فواتير الصيانة"
        ordering = ["-issued_at"]

    def __str__(self):
        return self.invoice_number or f"فاتورة #{self.pk}"

    def save(self, *args, **kwargs):
        is_new = self.pk is None
        super().save(*args, **kwargs)
        if is_new and not self.invoice_number:
            self.invoice_number = f"INV-{self.issued_at.year}-{self.pk:06d}"
            super().save(update_fields=["invoice_number"])

    def get_absolute_url(self):
        return reverse("custody:invoice_print", args=[self.pk])
