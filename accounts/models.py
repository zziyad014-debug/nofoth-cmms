from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """مستخدم النظام: إما حساب مسؤول (Admin) بصلاحية كاملة،
    أو حساب مقدّم طلب (Requester) مرتبط بفرع/مصنع/مركز تكلفة واحد فقط."""

    class Role(models.TextChoices):
        ADMIN = "ADMIN", "مسؤول النظام"
        REQUESTER = "REQUESTER", "مقدّم طلب (فرع/مصنع)"

    role = models.CharField("الدور", max_length=20, choices=Role.choices, default=Role.REQUESTER)
    site = models.ForeignKey(
        "locations.Site",
        verbose_name="الموقع (الفرع/المصنع)",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="users",
        help_text="إلزامي لحسابات مقدّمي الطلبات - يحدد التذاكر التي يمكنه رؤيتها",
    )
    phone = models.CharField("رقم الجوال", max_length=20, blank=True)

    class Meta:
        verbose_name = "مستخدم"
        verbose_name_plural = "المستخدمون"

    def __str__(self):
        base = self.get_full_name() or self.username
        if self.site_id:
            return f"{base} ({self.site})"
        return base

    @property
    def is_admin_role(self):
        return self.is_superuser or self.role == self.Role.ADMIN
