from django.contrib import messages
from django.contrib.auth.views import LoginView, LogoutView
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy

from core.mixins import admin_required

from .forms import ArabicLoginForm, SetPasswordForm, UserCreateForm, UserUpdateForm
from .models import User


class ArabicLoginView(LoginView):
    template_name = "registration/login.html"
    authentication_form = ArabicLoginForm
    redirect_authenticated_user = True


class ArabicLogoutView(LogoutView):
    next_page = "login"


@admin_required
def user_list(request):
    users = User.objects.select_related("site").order_by("role", "username")
    return render(request, "accounts/user_list.html", {"users": users})


@admin_required
def user_create(request):
    if request.method == "POST":
        form = UserCreateForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, f"تم إنشاء حساب المستخدم «{user.username}» بنجاح.")
            return redirect("accounts:user_list")
    else:
        form = UserCreateForm()
    return render(request, "accounts/user_form.html", {"form": form, "title": "إضافة مستخدم جديد"})


@admin_required
def user_update(request, pk):
    user = get_object_or_404(User, pk=pk)
    if request.method == "POST":
        form = UserUpdateForm(request.POST, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, "تم تحديث بيانات المستخدم.")
            return redirect("accounts:user_list")
    else:
        form = UserUpdateForm(instance=user)
    return render(request, "accounts/user_form.html", {"form": form, "title": f"تعديل بيانات: {user.username}"})


@admin_required
def user_set_password(request, pk):
    user = get_object_or_404(User, pk=pk)
    if request.method == "POST":
        form = SetPasswordForm(request.POST)
        if form.is_valid():
            user.set_password(form.cleaned_data["new_password1"])
            user.save()
            messages.success(request, f"تم تحديث كلمة مرور «{user.username}».")
            return redirect("accounts:user_list")
    else:
        form = SetPasswordForm()
    return render(request, "accounts/user_password_form.html", {"form": form, "target_user": user})


@admin_required
def user_toggle_active(request, pk):
    user = get_object_or_404(User, pk=pk)
    if request.method == "POST":
        user.is_active = not user.is_active
        user.save(update_fields=["is_active"])
        messages.success(request, f"تم {'تفعيل' if user.is_active else 'تعطيل'} حساب «{user.username}».")
    return redirect("accounts:user_list")
