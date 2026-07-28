from django.core.management.base import BaseCommand

from inventory.services import send_low_stock_alerts
from maintenance.services import send_pm_due_alerts


class Command(BaseCommand):
    """أمر يومي واحد يجمع كل التنبيهات (يُجدول عبر cron مرة يوميًا).
    مثال جدولة (crontab -e):
        0 7 * * * cd /path/to/cmms && /path/to/venv/bin/python manage.py run_daily_checks
    """
    help = "يشغّل كل الفحوصات اليومية: استحقاق الصيانة الوقائية ونقص المخزون."

    def handle(self, *args, **options):
        pm_count = send_pm_due_alerts()
        stock_count = send_low_stock_alerts()
        self.stdout.write(self.style.SUCCESS(
            f"اكتمل الفحص اليومي - صيانة وقائية مستحقة: {pm_count} | قطع منخفضة المخزون: {stock_count}"
        ))
