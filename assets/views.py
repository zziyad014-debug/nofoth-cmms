from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from core.mixins import admin_required
from workforce.models import Specialty

from .forms import EquipmentForm
from .models import Equipment


@login_required
def equipment_list(request):
    qs = Equipment.objects.select_related("site", "site__region")
    if not request.user.is_admin_role:
        qs = qs.filter(site_id=request.user.site_id) if request.user.site_id else qs.none()

    site_id = request.GET.get("site", "")
    category = request.GET.get("category", "")
    q = request.GET.get("q", "").strip()
    if site_id:
        qs = qs.filter(site_id=site_id)
    if category:
        qs = qs.filter(category=category)
    if q:
        qs = qs.filter(name__icontains=q) | qs.filter(asset_tag__icontains=q)

    from locations.models import Site
    context = {
        "equipment": qs.order_by("site__name", "name"),
        "sites": Site.objects.filter(is_active=True) if request.user.is_admin_role else None,
        "category_choices": Specialty.choices,
        "selected_site": site_id,
        "selected_category": category,
        "q": q,
    }
    return render(request, "assets/equipment_list.html", context)


@login_required
def equipment_detail(request, pk):
    equipment = get_object_or_404(Equipment, pk=pk)
    if not request.user.is_admin_role and request.user.site_id != equipment.site_id:
        raise PermissionDenied("لا يمكنك عرض معدات موقع آخر.")
    history = equipment.tickets.order_by("-created_at")
    return render(request, "assets/equipment_detail.html", {"equipment": equipment, "history": history})


@admin_required
def equipment_create(request):
    if request.method == "POST":
        form = EquipmentForm(request.POST)
        if form.is_valid():
            eq = form.save()
            messages.success(request, f"تمت إضافة المعدة «{eq.name}».")
            return redirect("assets:equipment_list")
    else:
        form = EquipmentForm()
    return render(request, "assets/equipment_form.html", {"form": form, "title": "تسجيل معدة جديدة"})


@admin_required
def equipment_update(request, pk):
    equipment = get_object_or_404(Equipment, pk=pk)
    if request.method == "POST":
        form = EquipmentForm(request.POST, instance=equipment)
        if form.is_valid():
            form.save()
            messages.success(request, "تم تحديث بيانات المعدة.")
            return redirect("assets:equipment_list")
    else:
        form = EquipmentForm(instance=equipment)
    return render(request, "assets/equipment_form.html", {"form": form, "title": f"تعديل: {equipment.name}"})
