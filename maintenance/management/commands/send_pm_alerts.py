from django.core.management.base import BaseCommand

from maintenance.services import send_pm_due_alerts


class Command(BaseCommand):
    help = "يرسل بريدًا إلكترونيًا للمسؤولين بمهام الصيانة الوقائية المستحقة أو القريبة من الاستحقاق."

    def handle(self, *args, **options):
        count = send_pm_due_alerts()
        self.stdout.write(self.style.SUCCESS(f"تم فحص خطط الصيانة الوقائية - عدد المهام المستحقة: {count}"))
