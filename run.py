"""
سكربت تشغيل موحّد للإنتاج (Railway/Docker).

يقوم بكل خطوات الإقلاع (makemigrations / migrate / seed_data / collectstatic)
داخل عملية بايثون واحدة مستمرة، ثم يستبدل نفسه بعملية gunicorn.

سبب وجود هذا الملف: على بعض بيئات الاستضافة، تسلسل عدة استدعاءات منفصلة لأمر
"python manage.py X && python manage.py Y && ..." كعمليات فرعية مستقلة قد يتعلّق
(hang) دون أي رسالة خطأ. أما استدعاء نفس الأوامر عبر call_command() داخل عملية
بايثون واحدة فيعمل بشكل موثوق وسريع. لذلك تم توحيد كل الخطوات هنا.
"""
import os
import sys

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "cmms.settings")

import django  # noqa: E402

django.setup()

from django.core.management import call_command  # noqa: E402

print(">>> makemigrations", flush=True)
call_command("makemigrations", "--noinput")

print(">>> migrate", flush=True)
call_command("migrate", "--noinput")

print(">>> seed_data", flush=True)
try:
    call_command("seed_data")
except Exception as exc:  # لا نمنع الإقلاع إن فشل الزرع لأي سبب
    print("!!! seed_data failed (continuing anyway):", repr(exc), flush=True)

print(">>> collectstatic", flush=True)
call_command("collectstatic", "--noinput")

port = os.environ.get("PORT", "8080")
workers = os.environ.get("WEB_CONCURRENCY", "3")
print(f">>> starting gunicorn on 0.0.0.0:{port}", flush=True)
sys.stdout.flush()

os.execvp(
    "gunicorn",
    [
        "gunicorn",
        "cmms.wsgi:application",
        "--bind",
        f"0.0.0.0:{port}",
        "--workers",
        workers,
    ],
)
