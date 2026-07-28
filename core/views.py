from datetime import timedelta

from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.utils import timezone


def home_redirect(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    return redirect("login")


@login_required
def dashboard(request):
    from tickets.models import Ticket
    from inventory.models import SparePart
    from maintenance.models import PMSchedule
    from django.db.models import F

    user = request.user

    if user.is_admin_role:
        tickets_qs = Ticket.objects.select_related("site", "fault_category")
        open_statuses = [Ticket.Status.NEW, Ticket.Status.ASSIGNED, Ticket.Status.IN_PROGRESS]
        context = {
            "is_admin_dashboard": True,
            "counts": {
                "new": tickets_qs.filter(status=Ticket.Status.NEW).count(),
                "assigned": tickets_qs.filter(status=Ticket.Status.ASSIGNED).count(),
                "in_progress": tickets_qs.filter(status=Ticket.Status.IN_PROGRESS).count(),
                "completed": tickets_qs.filter(status=Ticket.Status.COMPLETED).count(),
                "emergency_open": tickets_qs.filter(
                    status__in=open_statuses, priority=Ticket.Priority.EMERGENCY
                ).count(),
            },
            "recent_tickets": tickets_qs.order_by("-created_at")[:10],
            "low_stock_parts": SparePart.objects.filter(
                quantity_on_hand__lte=F("reorder_level"), is_active=True
            )[:10],
            "due_pm": PMSchedule.objects.filter(
                is_active=True, next_due_date__lte=timezone.now().date() + timedelta(days=settings.PM_ALERT_LEAD_DAYS)
            ).select_related("site")[:10],
        }
    else:
        my_tickets = Ticket.objects.filter(site=user.site).select_related("fault_category") if user.site_id else Ticket.objects.none()
        context = {
            "is_admin_dashboard": False,
            "my_tickets_open": my_tickets.exclude(status=Ticket.Status.COMPLETED).order_by("-created_at"),
            "my_tickets_recent": my_tickets.order_by("-created_at")[:10],
        }

    return render(request, "core/dashboard.html", context)
