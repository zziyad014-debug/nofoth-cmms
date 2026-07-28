from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from core.mixins import admin_required

from .forms import SparePartForm, StockReceiveForm
from .models import SparePart
from .services import receive_stock


@admin_required
def part_list(request):
    parts = SparePart.objects.select_related("site").order_by("name")
    low_only = request.GET.get("low_only") == "1"
    if low_only:
        from django.db.models import F
        parts = parts.filter(quantity_on_hand__lte=F("reorder_level"))
    return render(request, "inventory/part_list.html", {"parts": parts, "low_only": low_only})


@admin_required
def part_detail(request, pk):
    part = get_object_or_404(SparePart, pk=pk)
    movements = part.movements.select_related("ticket", "created_by").order_by("-created_at")[:50]
    receive_form = StockReceiveForm()
    return render(request, "inventory/part_detail.html", {
        "part": part, "movements": movements, "receive_form": receive_form,
    })


@admin_required
def part_create(request):
    if request.method == "POST":
        form = SparePartForm(request.POST)
        if form.is_valid():
            part = form.save()
            messages.success(request, f"تمت إضافة القطعة «{part.name}».")
            return redirect("inventory:part_list")
    else:
        form = SparePartForm()
    return render(request, "inventory/part_form.html", {"form": form, "title": "إضافة قطعة غيار"})


@admin_required
def part_update(request, pk):
    part = get_object_or_404(SparePart, pk=pk)
    if request.method == "POST":
        form = SparePartForm(request.POST, instance=part)
        if form.is_valid():
            form.save()
            messages.success(request, "تم تحديث بيانات القطعة.")
            return redirect("inventory:part_list")
    else:
        form = SparePartForm(instance=part)
    return render(request, "inventory/part_form.html", {"form": form, "title": f"تعديل: {part.name}"})


@admin_required
def part_receive(request, pk):
    part = get_object_or_404(SparePart, pk=pk)
    if request.method == "POST":
        form = StockReceiveForm(request.POST)
        if form.is_valid():
            receive_stock(part, form.cleaned_data["quantity"], user=request.user, note=form.cleaned_data.get("note", ""))
            messages.success(request, "تم تسجيل التوريد وتحديث الكمية.")
        else:
            messages.error(request, "تعذّر تسجيل التوريد.")
    return redirect("inventory:part_detail", pk=pk)
