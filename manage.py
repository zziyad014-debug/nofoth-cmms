#!/usr/bin/env python
"""أداة إدارة مشروع Django - نظام إدارة الصيانة (CMMS) - شركة نفوذ للمنتجات الغذائية"""
import os
import sys


def main():
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "cmms.settings")
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "تعذر استيراد Django. تأكد من تثبيت المتطلبات عبر: "
            "pip install -r requirements.txt"
        ) from exc
    execute_from_command_line(sys.argv)


if __name__ == "__main__":
    main()
