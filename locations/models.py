from django.db import models
from django.urls import reverse


class Region(models.Model):
    """المستوى الأول من البنية التنظيمية: المنطقة الجغرافية."""

    name = models.CharField("اسم المنطقة", max_length=100, unique=True)
    notes = models.CharField("ملاحظات", max_length=255, blank=True)

    class Meta:
        verbose_name = "منطقة"
        verbose_name_plural = "المناطق"
        ordering = ["name"]

    def __str__(self):
        return self.name

    @property
    def branch_count(self):
        return self.sites.filter(kind=Site.Kind.BRANCH).count()


class Site(models.Model):
    """المستوى الثاني: موقع فعلي - إما فرع ضمن شبكة الفروع، أو مركز تكلفة
    مستقل (مصنع/معمل/سكن عمال) منفصل عن شبكة الفروع."""

    class Kind(models.TextChoices):
        BRANCH = "BRANCH", "فرع"
        FACTORY = "FACTORY", "مصنع"
        WORKSHOP = "WORKSHOP", "معمل"
        HOUSING = "HOUSING", "سكن عمال"

    name = models.CharField("اسم الموقع", max_length=150)
    code = models.CharField("الرمز", max_length=20, unique=True)
    region = models.ForeignKey(Region, verbose_name="المنطقة", on_delete=models.PROTECT, related_name="sites")
    kind = models.CharField("النوع", max_length=20, choices=Kind.choices, default=Kind.BRANCH)
    address = models.CharField("العنوان", max_length=255, blank=True)
    phone = models.CharField("هاتف التواصل", max_length=20, blank=True)
    is_cost_center = models.BooleanField(
        "مركز تكلفة مستقل", default=False,
        help_text="يُفعّل تلقائيًا للمصانع والمعامل وسكن العمال (منفصلة عن شبكة الفروع)",
    )
    is_active = models.BooleanField("نشط", default=True)
    created_at = models.DateTimeField("تاريخ الإضافة", auto_now_add=True)

    class Meta:
        verbose_name = "موقع (فرع / مركز تكلفة)"
        verbose_name_plural = "المواقع (الفروع ومراكز التكلفة)"
        ordering = ["region__name", "kind", "name"]

    def __str__(self):
        return f"{self.name} - {self.region.name}"

    def save(self, *args, **kwargs):
        if self.kind != self.Kind.BRANCH:
            self.is_cost_center = True
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("locations:site_detail", args=[self.pk])
