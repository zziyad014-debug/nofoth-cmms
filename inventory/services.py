"""منطق عمل المخزون: التوريد، الاستهلاك المرتبط بالتذاكر، وتنبيهات نقص المخزون."""
from django.conf import settings
from django.core.mail import send_mail
from django.db import transaction

from .models import StockMovement, TicketPartUsage


@transaction.atomic
def consume_part_for_ticket(ticket, spare_part, quantity, user=None, note=""):
    """يسجل استهلاك قطعة غيار لصالح تذكرة معينة، وينقص الكمية من المخزون."""
    if quantity <= 0:
        raise ValueError("الكمية يجب أن تكون أكبر من صفر.")

    TicketPartUsage.objects.create(
        ticket=ticket, spare_part=spare_part, quantity=quantity, unit_cost_snapshot=spare_part.unit_cost,
    )
    StockMovement.objects.create(
        spare_part=spare_part, movement_type=StockMovement.MovementType.OUT,
        quantity=quantity, ticket=ticket, created_by=user, note=note or f"استهلاك لتذكرة {ticket.reference_number}",
    )
    spare_part.quantity_on_hand = spare_part.quantity_on_hand - quantity
    spare_part.save(update_fields=["quantity_on_hand"])
    return spare_part


@transaction.atomic
def receive_stock(spare_part, quantity, user=None, note=""):
    """تسجيل توريد/إضافة كمية جديدة للمخزون."""
    if quantity <= 0:
        raise ValueError("الكمية يجب أن تكون أكبر من صفر.")
    StockMovement.objects.create(
        spare_part=spare_part, movement_type=StockMovement.MovementType.IN,
        quantity=quantity, created_by=user, note=note,
    )
    spare_part.quantity_on_hand = spare_part.quantity_on_hand + quantity
    spare_part.save(update_fields=["quantity_on_hand"])
    return spare_part


def send_low_stock_alerts():
    """يرسل بريدًا للمسؤولين بقائمة القطع التي وصلت للحد الأدنى (تُستدعى عبر أمر إداري مجدول)."""
    from django.db.models import F
    from .models import SparePart

    recipients = settings.ADMIN_NOTIFICATION_EMAILS
    low_parts = SparePart.objects.filter(quantity_on_hand__lte=F("reorder_level"), is_active=True)
    if not low_parts.exists() or not recipients:
        return low_parts.count()

    lines = [f"- {p.name} ({p.code}): المتبقي {p.quantity_on_hand} {p.unit} / حد الطلب {p.reorder_level}" for p in low_parts]
    message = "القطع التالية وصلت لحد إعادة الطلب أو أقل:\n\n" + "\n".join(lines)
    send_mail(
        f"[{settings.COMPANY_NAME}] تنبيه نقص مخزون قطع الغيار",
        message, settings.DEFAULT_FROM_EMAIL, recipients, fail_silently=True,
    )
    return low_parts.count()
