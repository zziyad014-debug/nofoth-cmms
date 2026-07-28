from django.urls import path

from . import views

app_name = "reports"

urlpatterns = [
    path("branches/", views.branch_report, name="branch_report"),
    path("technicians/", views.technician_report, name="technician_report"),
    path("equipment/", views.equipment_report, name="equipment_report"),
    path("monthly-summary/", views.monthly_summary, name="monthly_summary"),
    path("export/tickets.csv", views.export_tickets_csv, name="export_tickets_csv"),
    path("export/tickets.xlsx", views.export_tickets_xlsx, name="export_tickets_xlsx"),
]
