"""أدوات مشتركة للتحكم في الصلاحيات (RBAC) عبر كل التطبيقات."""
from functools import wraps

from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied
from django.shortcuts import redirect


class AdminRequiredMixin(LoginRequiredMixin):
    """يسمح فقط لحسابات المسؤول (Admin) بالوصول للعرض."""

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        if not request.user.is_admin_role:
            raise PermissionDenied("هذه الصفحة مخصصة لحساب المسؤول فقط.")
        return super().dispatch(request, *args, **kwargs)


def admin_required(view_func):
    """ديكوريتر لعروض الدوال (function-based views) يقيّدها على المسؤول فقط."""

    @wraps(view_func)
    def _wrapped(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect("login")
        if not request.user.is_admin_role:
            raise PermissionDenied("هذه الصفحة مخصصة لحساب المسؤول فقط.")
        return view_func(request, *args, **kwargs)

    return _wrapped


def visible_tickets_queryset(user, queryset):
    """يقيّد أي queryset تذاكر حسب صلاحية المستخدم: المسؤول يرى الكل،
    ومقدّم الطلب يرى تذاكر موقعه فقط."""
    if user.is_admin_role:
        return queryset
    if user.site_id:
        return queryset.filter(site_id=user.site_id)
    return queryset.none()
