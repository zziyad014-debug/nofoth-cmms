from django.db import models
from django.urls import reverse


class Specialty(models.TextChoices):
    ELECTRICAL = "ELECTRICAL", "كهرباء"
    HVAC = "HVAC", "تكييف وتبريد"
    PLUMBING = "PLUMBING", "سباكة"
    ELEVATORS = "ELEVATORS", "مصاعد"
    GENERATORS = "GENERATORS", "مولدات"
    FIRE_SAFETY = "FIRE_SAFETY", "حريق وسلامة"
    OTHER = "OTHER", "أخرى"


class Technician(models.Model):
    """فني صيانة داخلي تابع للشركة."""

    name = models.CharField("الاسم", max_length=150)
    phone = models.CharField("رقم الجوال", max_length=20, blank=True)
    email = models.EmailField("البريد الإلكتروني", blank=True)
    base_site = models.ForeignKey(
        "locations.Site", verbose_name="موقع العمل الأساسي",
        on_delete=models.SET_NULL, null=True, blank=True, related_name="technicians",
    )
    specialty = models.CharField("التخصص", max_length=20, choices=Specialty.choices, default=Specialty.OTHER)
    hire_date = models.DateField("تاريخ الالتحاق", null=True, blank=True)
    is_active = models.BooleanField("نشط", default=True)
    notes = models.TextField("ملاحظات", blank=True)

    class Meta:
        verbose_name = "فني داخلي"
        verbose_name_plural = "الفنيون الداخليون"
        ordering = ["name"]

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("workforce:technician_detail", args=[self.pk])

    def performance_stats(self):
        from tickets.models import Ticket
        qs = self.tickets.all()
        completed = qs.filter(status=Ticket.Status.COMPLETED)
        avg_response = _avg_response_hours(qs)
        avg_quality = completed.exclude(quality_rating__isnull=True).aggregate(
            models.Avg("quality_rating")
        )["quality_rating__avg"]
        return {
            "total_assigned": qs.count(),
            "completed": completed.count(),
            "avg_response_hours": avg_response,
            "avg_quality": round(avg_quality, 1) if avg_quality else None,
            "total_cost": completed.aggregate(models.Sum("repair_cost"))["repair_cost__sum"] or 0,
        }


class Contractor(models.Model):
    """مقاول صيانة خارجي معتمد - مصنّف حسب التخصص والمنطقة."""

    company_name = models.CharField("اسم المقاول / الشركة", max_length=150)
    contact_person = models.CharField("مسؤول التواصل", max_length=150, blank=True)
    phone = models.CharField("رقم الجوال", max_length=20, blank=True)
    email = models.EmailField("البريد الإلكتروني", blank=True)
    specialty = models.CharField("التخصص", max_length=20, choices=Specialty.choices, default=Specialty.OTHER)
    region = models.ForeignKey(
        "locations.Region", verbose_name="منطقة الخدمة",
        on_delete=models.SET_NULL, null=True, blank=True, related_name="contractors",
    )
    pricing_notes = models.TextField("التسعير المتفق عليه", blank=True)
    is_active = models.BooleanField("نشط / معتمد", default=True)
    notes = models.TextField("ملاحظات", blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "مقاول خارجي"
        verbose_name_plural = "المقاولون الخارجيون"
        ordering = ["specialty", "company_name"]

    def __str__(self):
        return f"{self.company_name} ({self.get_specialty_display()})"

    def get_absolute_url(self):
        return reverse("workforce:contractor_detail", args=[self.pk])

    def performance_stats(self):
        from tickets.models import Ticket
        qs = self.tickets.all()
        completed = qs.filter(status=Ticket.Status.COMPLETED)
        avg_response = _avg_response_hours(qs)
        avg_quality = completed.exclude(quality_rating__isnull=True).aggregate(
            models.Avg("quality_rating")
        )["quality_rating__avg"]
        return {
            "total_assigned": qs.count(),
            "completed": completed.count(),
            "avg_response_hours": avg_response,
            "avg_quality": round(avg_quality, 1) if avg_quality else None,
            "total_cost": completed.aggregate(models.Sum("repair_cost"))["repair_cost__sum"] or 0,
        }


def _avg_response_hours(tickets_qs):
    """متوسط زمن الاستجابة بالساعات: من وقت إنشاء التذكرة حتى أول تعيين لها."""
    durations = []
    for t in tickets_qs.exclude(assigned_at__isnull=True):
        delta = t.assigned_at - t.created_at
        durations.append(delta.total_seconds() / 3600.0)
    if not durations:
        return None
    return round(sum(durations) / len(durations), 1)
