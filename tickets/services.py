"""منطق عمل التذاكر: تغيير الحالة مع تسجيل سجل تاريخي، والإشعارات."""
from django.conf import settings
from django.core.mail import send_mail
from django.utils import timezone

from .models import Ticket, TicketStatusHistory


def change_ticket_status(ticket: Ticket, new_status: str, user, note: str = ""):
    """ينفذ انتقال حالة التذكرة، ويسجّل الحدث في سجل التاريخ (audit trail)."""
    old_status = ticket.status
    if old_status == new_status:
        return ticket

    ticket.status = new_status
    if new_status == Ticket.Status.COMPLETED and not ticket.completed_at:
        ticket.completed_at = timezone.now()
    if new_status != Ticket.Status.COMPLETED:
        ticket.completed_at = None
    ticket.save()

    TicketStatusHistory.objects.create(
        ticket=ticket, old_status=old_status, new_status=new_status,
        changed_by=user if getattr(user, "is_authenticated", False) else None,
        note=note,
    )
    return ticket


def assign_ticket(ticket: Ticket, technician=None, contractor=None, user=None, note: str = ""):
    """تعيين فني داخلي أو مقاول خارجي للتذكرة، وتحديث الحالة تلقائيًا إلى (موكّل لفني)."""
    ticket.assigned_technician = technician
    ticket.assigned_contractor = contractor
    if not ticket.assigned_at:
        ticket.assigned_at = timezone.now()
    ticket.save()

    if ticket.status == Ticket.Status.NEW:
        change_ticket_status(ticket, Ticket.Status.ASSIGNED, user, note or "تم تعيين المسؤول عن التذكرة")
    else:
        TicketStatusHistory.objects.create(
            ticket=ticket, old_status=ticket.status, new_status=ticket.status,
            changed_by=user if getattr(user, "is_authenticated", False) else None,
            note=note or "تم تحديث جهة التنفيذ",
        )
    return ticket


def notify_new_ticket(ticket: Ticket):
    """إرسال إشعار بريدي للمسؤولين عند إنشاء تذكرة جديدة (يعمل افتراضيًا كطباعة في السجل)."""
    recipients = settings.ADMIN_NOTIFICATION_EMAILS
    if not recipients:
        return
    subject = f"[{settings.COMPANY_NAME}] تذكرة صيانة جديدة {ticket.reference_number}"
    message = (
        f"تم تقديم تذكرة صيانة جديدة.\n\n"
        f"الرقم المرجعي: {ticket.reference_number}\n"
        f"الموقع: {ticket.site}\n"
        f"نوع العطل: {ticket.get_fault_type_display()}\n"
        f"الأولوية: {ticket.get_priority_display()}\n"
        f"الوصف: {ticket.description}\n"
    )
    send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, recipients, fail_silently=True)
