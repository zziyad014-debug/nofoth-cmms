from django.conf import settings
from django.db import models
from django.urls import reverse


class SparePart(models.Model):
    """قطعة غيار في المخزون - قد تكون مركزية أو خاصة بموقع معيّن."""

    name = models.CharField("اسم القطعة", max_length=150)
    code = models.CharField("الرمز / الكود", max_length=40, unique=True)
    unit = models.CharField("وحدة القياس", max_length=30, default="قطعة")
    site = models.ForeignKey(
        "locations.Site", verbose_name="الموقع (اتركه فارغًا للمخزون المركزي)",
        on_delete=models.SET_NULL, null=True, blank=True, related_name="spare_parts",
    )
    quantity_on_hand = models.DecimalField("الكمية الحالية", max_digits=10, decimal_places=2, default=0)
    reorder_level = models.DecimalField("حد إعادة الطلب", max_digits=10, decimal_places=2, default=5)
    unit_cost = models.DecimalField("تكلفة الوحدة (ريال)", max_digits=10, decimal_places=2, default=0)
    is_active = models.BooleanField("نشطة", default=True)
    notes = models.TextField("ملاحظات", blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "قطعة غيار"
        verbose_name_plural = "مخزون قطع الغيار"
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.code})"

    def get_absolute_url(self):
        return reverse("inventory:part_detail", args=[self.pk])

    @property
    def is_low_stock(self):
        return self.quantity_on_hand <= self.reorder_level


class StockMovement(models.Model):
    """حركة مخزون: إضافة (توريد) أو سحب (استهلاك) أو تسوية."""

    class MovementType(models.TextChoices):
        IN = "IN", "إضافة / توريد"
        OUT = "OUT", "سحب / استهلاك"
        ADJUST = "ADJUST", "تسوية جرد"

    spare_part = models.ForeignKey(SparePart, on_delete=models.CASCADE, related_name="movements")
    movement_type = models.CharField(max_length=10, choices=MovementType.choices)
    quantity = models.DecimalField("الكمية", max_digits=10, decimal_places=2)
    ticket = models.ForeignKey(
        "tickets.Ticket", on_delete=models.SET_NULL, null=True, blank=True, related_name="stock_movements",
    )
    note = models.CharField("ملاحظة", max_length=255, blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "حركة مخزون"
        verbose_name_plural = "حركات المخزون"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.spare_part} - {self.get_movement_type_display()} ({self.quantity})"


class TicketPartUsage(models.Model):
    """ربط استهلاك قطعة غيار محددة بتذكرة صيانة معيّنة."""

    ticket = models.ForeignKey("tickets.Ticket", on_delete=models.CASCADE, related_name="part_usages")
    spare_part = models.ForeignKey(SparePart, on_delete=models.PROTECT, related_name="ticket_usages")
    quantity = models.DecimalField("الكمية المستخدمة", max_digits=10, decimal_places=2)
    unit_cost_snapshot = models.DecimalField("تكلفة الوحدة وقت الاستخدام", max_digits=10, decimal_places=2, default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "استهلاك قطعة لتذكرة"
        verbose_name_plural = "استهلاكات القطع للتذاكر"
        ordering = ["-created_at"]

    @property
    def total_cost(self):
        return self.quantity * self.unit_cost_snapshot

    def __str__(self):
        return f"{self.spare_part} × {self.quantity} - {self.ticket.reference_number}"
