from django.urls import path

from . import views

app_name = "tickets"

urlpatterns = [
    path("", views.ticket_list, name="ticket_list"),
    path("new/", views.ticket_create, name="ticket_create"),
    path("<int:pk>/", views.ticket_detail, name="ticket_detail"),
    path("<int:pk>/assign/", views.ticket_assign, name="ticket_assign"),
    path("<int:pk>/status/<str:new_status>/", views.ticket_change_status, name="ticket_change_status"),
    path("<int:pk>/cost/", views.ticket_update_cost, name="ticket_update_cost"),
    path("<int:pk>/parts/", views.ticket_add_part_usage, name="ticket_add_part_usage"),
]
