from django.urls import path

from . import views

app_name = "locations"

urlpatterns = [
    path("regions/", views.region_list, name="region_list"),
    path("regions/new/", views.region_create, name="region_create"),
    path("", views.site_list, name="site_list"),
    path("new/", views.site_create, name="site_create"),
    path("<int:pk>/", views.site_detail, name="site_detail"),
    path("<int:pk>/edit/", views.site_update, name="site_update"),
]
