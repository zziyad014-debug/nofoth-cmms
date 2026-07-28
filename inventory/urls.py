from django.urls import path

from . import views

app_name = "inventory"

urlpatterns = [
    path("", views.part_list, name="part_list"),
    path("new/", views.part_create, name="part_create"),
    path("<int:pk>/", views.part_detail, name="part_detail"),
    path("<int:pk>/edit/", views.part_update, name="part_update"),
    path("<int:pk>/receive/", views.part_receive, name="part_receive"),
]
