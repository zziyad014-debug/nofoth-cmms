from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from core import views as core_views
from accounts import views as accounts_views

urlpatterns = [
    path("django-admin/", admin.site.urls),
    path("", core_views.home_redirect, name="home"),
    path("login/", accounts_views.ArabicLoginView.as_view(), name="login"),
    path("logout/", accounts_views.ArabicLogoutView.as_view(), name="logout"),
    path("accounts/", include("accounts.urls")),
    path("dashboard/", include("core.urls")),
    path("tickets/", include("tickets.urls")),
    path("locations/", include("locations.urls")),
    path("workforce/", include("workforce.urls")),
    path("assets/", include("assets.urls")),
    path("maintenance/", include("maintenance.urls")),
    path("inventory/", include("inventory.urls")),
    path("custody/", include("custody.urls")),
    path("reports/", include("reports.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
