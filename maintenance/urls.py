from django.urls import path

from . import views

app_name = "maintenance"

urlpatterns = [
    path("", views.schedule_list, name="schedule_list"),
    path("new/", views.schedule_create, name="schedule_create"),
    path("<int:pk>/", views.schedule_detail, name="schedule_detail"),
    path("<int:pk>/edit/", views.schedule_update, name="schedule_update"),
    path("<int:pk>/done/", views.schedule_mark_done, name="schedule_mark_done"),
]
