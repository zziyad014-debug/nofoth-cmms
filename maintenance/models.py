import datetime

from django.conf import settings
from django.db import models
from django.urls import reverse
from django.utils import timezone

from workforce.models import Specialty


class PMSchedule(models.Model):
    """خطة صيانة وقائية دورية لموقع أو معدة معينة (مثال: تنظيف فلاتر التكييف كل 30 يوم)."""

    title = models.CharField("عنوان المهمة", max_length=200)
    site = models.ForeignKey(
        "locations.Site", verbose_name="الموقع", on_delete=models.CASCADE, related_name="pm_schedules",
    )
    equipment = models.ForeignKey(
        "assets.Equipment", verbose_name="المعدة (اختياري)", on_delete=models.SET_NULL,
        null=True, blank=True, related_name="pm_schedules",
    )
    category = models.CharField("نوع الصيانة", max_length=20, choices=Specialty.choices, default=Specialty.HVAC)
    frequency_days = models.PositiveIntegerField("التكرار (كل كم يوم)", default=30)
    assigned_technician = models.ForeignKey(
        "workforce.Technician", on_delete=models.SET_NULL, null=True, blank=True, related_name="pm_schedules",
    )
    assigned_contractor = models.ForeignKey(
        "workforce.Contractor", on_delete=models.SET_NULL, null=True, blank=True, related_name="pm_schedules",
    )
    description = models.TextField("وصف المهمة", blank=True)
    last_done_date = models.DateField("تاريخ آخر تنفيذ", null=True, blank=True)
    next_due_date = models.DateField("تاريخ الاستحقاق القادم")
    is_active = models.BooleanField("نشطة", default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "خطة صيانة وقائية"
        verbose_name_plural = "الصيانة الوقائية"
        ordering = ["next_due_date"]

    def __str__(self):
        return f"{self.title} - {self.site}"

    def save(self, *args, **kwargs):
        if not self.next_due_date:
            base = self.last_done_date or timezone.now().date()
            self.next_due_date = base + datetime.timedelta(days=self.frequency_days)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("maintenance:schedule_detail", args=[self.pk])

    @property
    def is_overdue(self):
        return self.next_due_date < timezone.now().date()

    @property
    def days_until_due(self):
        return (self.next_due_date - timezone.now().date()).days

    def mark_done(self, performed_at=None, notes="", performed_by_user=None, performed_by_text=""):
        performed_at = performed_at or timezone.now().date()
        log = PMLog.objects.create(
            schedule=self, performed_at=performed_at, notes=notes,
            performed_by_user=performed_by_user, performed_by_text=performed_by_text,
        )
        self.last_done_date = performed_at
        self.next_due_date = performed_at + datetime.timedelta(days=self.frequency_days)
        self.save(update_fields=["last_done_date", "next_due_date"])
        return log


class PMLog(models.Model):
    """سجل تنفيذ فعلي لمهمة صيانة وقائية."""

    schedule = models.ForeignKey(PMSchedule, on_delete=models.CASCADE, related_name="logs")
    performed_at = models.DateField("تاريخ التنفيذ")
    performed_by_user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="pm_logs_done",
    )
    performed_by_text = models.CharField("منفّذ المهمة (فني/مقاول)", max_length=150, blank=True)
    notes = models.TextField("ملاحظات", blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "سجل تنفيذ صيانة وقائية"
        verbose_name_plural = "سجلات تنفيذ الصيانة الوقائية"
        ordering = ["-performed_at"]

    def __str__(self):
        return f"{self.schedule.title} - {self.performed_at}"
