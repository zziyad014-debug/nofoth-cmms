from django.db import models
from django.urls import reverse

from workforce.models import Specialty


class Equipment(models.Model):
    """معدة / جهاز مسجّل في سجل الأصول - مرتبط بموقع (فرع/مصنع) محدد."""

    name = models.CharField("اسم المعدة / الجهاز", max_length=150)
    asset_tag = models.CharField("الرقم التعريفي (Asset Tag)", max_length=40, unique=True)
    site = models.ForeignKey(
        "locations.Site", verbose_name="الموقع", on_delete=models.PROTECT, related_name="equipment",
    )
    category = models.CharField("نوع المعدة", max_length=20, choices=Specialty.choices, default=Specialty.OTHER)
    manufacturer = models.CharField("الشركة المصنّعة", max_length=100, blank=True)
    model_number = models.CharField("رقم الموديل", max_length=100, blank=True)
    install_date = models.DateField("تاريخ التركيب", null=True, blank=True)
    is_active = models.BooleanField("نشطة / بالخدمة", default=True)
    notes = models.TextField("ملاحظات", blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "معدة / أصل"
        verbose_name_plural = "سجل المعدات والأصول"
        ordering = ["site__name", "name"]

    def __str__(self):
        return f"{self.name} ({self.asset_tag})"

    def get_absolute_url(self):
        return reverse("assets:equipment_detail", args=[self.pk])

    @property
    def failure_count(self):
        return self.tickets.count()
