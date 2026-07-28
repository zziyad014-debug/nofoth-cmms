from django.conf import settings
from django.db import models
from django.urls import reverse
from django.utils import timezone

from workforce.models import Specialty


class Ticket(models.Model):
    """تذكرة صيانة - الوحدة المركزية للنظام."""

    class Priority(models.TextChoices):
        NORMAL = "NORMAL", "عادي"
        URGENT = "URGENT", "عاجل"
        EMERGENCY = "EMERGENCY", "طارئ"

    class Status(models.TextChoices):
        NEW = "NEW", "جديد"
        ASSIGNED = "ASSIGNED", "موكّل لفني"
        IN_PROGRESS = "IN_PROGRESS", "قيد التنفيذ"
        COMPLETED = "COMPLETED", "مكتمل"
        CANCELLED = "CANCELLED", "ملغي"

    QUALITY_CHOICES = [(i, "★" * i) for i in range(1, 6)]

    reference_number = models.CharField("الرقم المرجعي", max_length=30, unique=True, blank=True, editable=False)

    site = models.ForeignKey(
        "locations.Site", verbose_name="الفرع / الموقع", on_delete=models.PROTECT, related_name="tickets",
    )
    requester = models.ForeignKey(
        settings.AUTH_USER_MODEL, verbose_name="مقدّم الطلب", on_delete=models.SET_NULL,
        null=True, blank=True, related_name="submitted_tickets",
    )
    requester_name = models.CharField("اسم مقدّم الطلب", max_length=150, blank=True)

    fault_type = models.CharField("نوع العطل", max_length=20, choices=Specialty.choices)
    description = models.TextField("وصف المشكلة")
    priority = models.CharField("الأولوية", max_length=20, choices=Priority.choices, default=Priority.NORMAL)
    status = models.CharField("الحالة", max_length=20, choices=Status.choices, default=Status.NEW)

    equipment = models.ForeignKey(
        "assets.Equipment", verbose_name="المعدة المرتبطة", on_delete=models.SET_NULL,
        null=True, blank=True, related_name="tickets",
    )
    assigned_technician = models.ForeignKey(
        "workforce.Technician", verbose_name="الفني الداخلي المكلّف", on_delete=models.SET_NULL,
        null=True, blank=True, related_name="tickets",
    )
    assigned_contractor = models.ForeignKey(
        "workforce.Contractor", verbose_name="المقاول الخارجي المكلّف", on_delete=models.SET_NULL,
        null=True, blank=True, related_name="tickets",
    )
    assigned_at = models.DateTimeField("تاريخ التعيين", null=True, blank=True)

    repair_cost = models.DecimalField("تكلفة الإصلاح (ريال)", max_digits=10, decimal_places=2, default=0)
    used_parts = models.BooleanField("تم استخدام قطع غيار", default=False)
    parts_description = models.CharField("وصف القطع (اختياري)", max_length=255, blank=True)

    quality_rating = models.PositiveSmallIntegerField(
        "تقييم جودة الشغل", null=True, blank=True, choices=QUALITY_CHOICES,
    )
    admin_notes = models.TextField("ملاحظات المسؤول", blank=True)

    created_at = models.DateTimeField("تاريخ الإنشاء", auto_now_add=True)
    updated_at = models.DateTimeField("آخر تحديث", auto_now=True)
    completed_at = models.DateTimeField("تاريخ الإكمال", null=True, blank=True)

    class Meta:
        verbose_name = "تذكرة صيانة"
        verbose_name_plural = "تذاكر الصيانة"
        ordering = ["-created_at"]

    def __str__(self):
        return self.reference_number or f"تذكرة #{self.pk}"

    def save(self, *args, **kwargs):
        is_new = self.pk is None
        super().save(*args, **kwargs)
        if is_new and not self.reference_number:
            year = self.created_at.year if self.created_at else timezone.now().year
            self.reference_number = f"MT-{year}-{self.pk:06d}"
            super().save(update_fields=["reference_number"])

    def get_absolute_url(self):
        return reverse("tickets:ticket_detail", args=[self.pk])

    @property
    def assignee_display(self):
        if self.assigned_technician_id:
            return f"{self.assigned_technician} (فني داخلي)"
        if self.assigned_contractor_id:
            return f"{self.assigned_contractor} (مقاول خارجي)"
        return "لم يُعيّن بعد"

    @property
    def is_open(self):
        return self.status not in (self.Status.COMPLETED, self.Status.CANCELLED)

    @property
    def resolution_hours(self):
        if self.completed_at:
            return round((self.completed_at - self.created_at).total_seconds() / 3600.0, 1)
        return None


class TicketStatusHistory(models.Model):
    """سجل تاريخي (Audit Trail) يوثّق كل تغيير في حالة التذكرة."""

    ticket = models.ForeignKey(Ticket, on_delete=models.CASCADE, related_name="history")
    old_status = models.CharField(max_length=20, choices=Ticket.Status.choices, blank=True)
    new_status = models.CharField(max_length=20, choices=Ticket.Status.choices)
    changed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="ticket_status_changes",
    )
    note = models.CharField(max_length=255, blank=True)
    changed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "سجل تغيير حالة"
        verbose_name_plural = "سجل تغييرات الحالة"
        ordering = ["changed_at"]

    def __str__(self):
        return f"{self.ticket.reference_number}: {self.old_status} → {self.new_status}"
