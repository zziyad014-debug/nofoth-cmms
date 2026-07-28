from django.urls import path

from . import views

app_name = "custody"

urlpatterns = [
    path("", views.period_list, name="period_list"),
    path("new/", views.period_create, name="period_create"),
    path("<int:pk>/", views.period_detail, name="period_detail"),
    path("expenses/new/", views.expense_create, name="expense_create"),
    path("expenses/<int:pk>/print/", views.expense_print, name="expense_print"),
    path("invoices/new/", views.invoice_create, name="invoice_create"),
    path("invoices/<int:pk>/print/", views.invoice_print, name="invoice_print"),
    path("monthly-report/", views.monthly_report, name="monthly_report"),
]
