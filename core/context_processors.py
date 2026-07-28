from django.conf import settings
from django.db.models import F


def branding(request):
    """يوفر اسم الشركة وبعض المتغيرات العامة لكل القوالب (عدد التذاكر المفتوحة ونقص المخزون للمسؤول)."""
    pending_count = None
    low_stock_count = None
    if getattr(request, "user", None) and request.user.is_authenticated and getattr(request.user, "is_admin_role", False):
        from tickets.models import Ticket
        from inventory.models import SparePart
        pending_count = Ticket.objects.filter(
            status__in=[Ticket.Status.NEW, Ticket.Status.ASSIGNED, Ticket.Status.IN_PROGRESS]
        ).count()
        low_stock_count = SparePart.objects.filter(
            quantity_on_hand__lte=F("reorder_level")
        ).count()
    return {
        "COMPANY_NAME": settings.COMPANY_NAME,
        "nav_pending_tickets": pending_count,
        "nav_low_stock": low_stock_count,
    }
