from django.urls import path

from . import views

app_name = "workforce"

urlpatterns = [
    path("technicians/", views.technician_list, name="technician_list"),
    path("technicians/new/", views.technician_create, name="technician_create"),
    path("technicians/<int:pk>/", views.technician_detail, name="technician_detail"),
    path("technicians/<int:pk>/edit/", views.technician_update, name="technician_update"),
    path("technicians/<int:pk>/delete/", views.technician_delete, name="technician_delete"),

    path("contractors/", views.contractor_list, name="contractor_list"),
    path("contractors/new/", views.contractor_create, name="contractor_create"),
    path("contractors/<int:pk>/", views.contractor_detail, name="contractor_detail"),
    path("contractors/<int:pk>/edit/", views.contractor_update, name="contractor_update"),
    path("contractors/<int:pk>/delete/", views.contractor_delete, name="contractor_delete"),
]
