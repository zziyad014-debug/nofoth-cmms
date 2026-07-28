from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from core.mixins import admin_required

from .forms import PMDoneForm, PMScheduleForm
from .models import PMSchedule


@admin_required
def schedule_list(request):
    schedules = PMSchedule.objects.select_related("site", "equipment").order_by("next_due_date")
    due_only = request.GET.get("due_only") == "1"
    if due_only:
        schedules = schedules.filter(is_active=True, next_due_date__lte=timezone.now().date())
    return render(request, "maintenance/schedule_list.html", {"schedules": schedules, "due_only": due_only, "today": timezone.now().date()})


@admin_required
def schedule_detail(request, pk):
    schedule = get_object_or_404(PMSchedule, pk=pk)
    logs = schedule.logs.order_by("-performed_at")
    done_form = PMDoneForm(initial={"performed_at": timezone.now().date()})
    return render(request, "maintenance/schedule_detail.html", {"schedule": schedule, "logs": logs, "done_form": done_form})


@admin_required
def schedule_create(request):
    if request.method == "POST":
        form = PMScheduleForm(request.POST)
        if form.is_valid():
            schedule = form.save()
            messages.success(request, f"تمت إضافة خطة الصيانة الوقائية «{schedule.title}».")
            return redirect("maintenance:schedule_list")
    else:
        form = PMScheduleForm()
    return render(request, "maintenance/schedule_form.html", {"form": form, "title": "إضافة خطة صيانة وقائية"})


@admin_required
def schedule_update(request, pk):
    schedule = get_object_or_404(PMSchedule, pk=pk)
    if request.method == "POST":
        form = PMScheduleForm(request.POST, instance=schedule)
        if form.is_valid():
            form.save()
            messages.success(request, "تم تحديث الخطة.")
            return redirect("maintenance:schedule_list")
    else:
        form = PMScheduleForm(instance=schedule)
    return render(request, "maintenance/schedule_form.html", {"form": form, "title": f"تعديل: {schedule.title}"})


@admin_required
def schedule_mark_done(request, pk):
    schedule = get_object_or_404(PMSchedule, pk=pk)
    if request.method == "POST":
        form = PMDoneForm(request.POST)
        if form.is_valid():
            schedule.mark_done(
                performed_at=form.cleaned_data["performed_at"],
                notes=form.cleaned_data.get("notes", ""),
                performed_by_user=request.user,
                performed_by_text=form.cleaned_data.get("performed_by_text", ""),
            )
            messages.success(request, "تم تسجيل تنفيذ المهمة وتحديث الموعد القادم.")
        else:
            messages.error(request, "تعذّر التسجيل، يرجى مراجعة الحقول.")
    return redirect("maintenance:schedule_detail", pk=pk)
