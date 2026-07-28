from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render

from core.mixins import admin_required

from .forms import RegionForm, SiteForm
from .models import Region, Site


@admin_required
def region_list(request):
    regions = Region.objects.prefetch_related("sites")
    return render(request, "locations/region_list.html", {"regions": regions})


@admin_required
def region_create(request):
    if request.method == "POST":
        form = RegionForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "تمت إضافة المنطقة.")
            return redirect("locations:region_list")
    else:
        form = RegionForm()
    return render(request, "locations/region_form.html", {"form": form, "title": "إضافة منطقة"})


@admin_required
def site_list(request):
    sites = Site.objects.select_related("region").order_by("region__name", "kind", "name")
    kind = request.GET.get("kind", "")
    region_id = request.GET.get("region", "")
    if kind:
        sites = sites.filter(kind=kind)
    if region_id:
        sites = sites.filter(region_id=region_id)
    return render(request, "locations/site_list.html", {
        "sites": sites,
        "regions": Region.objects.all(),
        "kind_choices": Site.Kind.choices,
        "selected_kind": kind,
        "selected_region": region_id,
    })


@login_required
def site_detail(request, pk):
    site = get_object_or_404(Site, pk=pk)
    if not request.user.is_admin_role and request.user.site_id != site.id:
        raise PermissionDenied("لا يمكنك عرض بيانات موقع آخر.")
    tickets = site.tickets.select_related("fault_category").order_by("-created_at")[:20]
    equipment = site.equipment.all()
    return render(request, "locations/site_detail.html", {
        "site": site, "tickets": tickets, "equipment": equipment,
    })


@admin_required
def site_create(request):
    if request.method == "POST":
        form = SiteForm(request.POST)
        if form.is_valid():
            site = form.save()
            messages.success(request, f"تمت إضافة الموقع «{site.name}».")
            return redirect("locations:site_list")
    else:
        form = SiteForm()
    return render(request, "locations/site_form.html", {"form": form, "title": "إضافة موقع جديد"})


@admin_required
def site_update(request, pk):
    site = get_object_or_404(Site, pk=pk)
    if request.method == "POST":
        form = SiteForm(request.POST, instance=site)
        if form.is_valid():
            form.save()
            messages.success(request, "تم تحديث بيانات الموقع.")
            return redirect("locations:site_list")
    else:
        form = SiteForm(instance=site)
    return render(request, "locations/site_form.html", {"form": form, "title": f"تعديل: {site.name}"})
