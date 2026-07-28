"""تنبيهات استحقاق الصيانة الوقائية."""
import datetime

from django.conf import settings
from django.core.mail import send_mail
from django.utils import timezone

from .models import PMSchedule


def send_pm_due_alerts():
    """يرسل بريدًا للمسؤولين بقائمة مهام الصيانة الوقائية المستحقة أو القريبة من الاستحقاق."""
    today = timezone.now().date()
    horizon = today + datetime.timedelta(days=settings.PM_ALERT_LEAD_DAYS)
    due = PMSchedule.objects.filter(is_active=True, next_due_date__lte=horizon).select_related("site")

    recipients = settings.ADMIN_NOTIFICATION_EMAILS
    if not due.exists() or not recipients:
        return due.count()

    lines = []
    for s in due:
        status = "متأخرة" if s.next_due_date < today else "مستحقة قريبًا"
        lines.append(f"- {s.title} ({s.site}) - الاستحقاق: {s.next_due_date} [{status}]")
    message = "مهام الصيانة الوقائية التالية مستحقة أو قريبة من الاستحقاق:\n\n" + "\n".join(lines)
    send_mail(
        f"[{settings.COMPANY_NAME}] تنبيه استحقاق صيانة وقائية",
        message, settings.DEFAULT_FROM_EMAIL, recipients, fail_silently=True,
    )
    return due.count()
