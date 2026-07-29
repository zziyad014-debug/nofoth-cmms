"""
إعدادات مشروع نظام إدارة الصيانة (CMMS) - شركة نفوذ للمنتجات الغذائية
"""
import os
from pathlib import Path

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

BASE_DIR = Path(__file__).resolve().parent.parent


def env_bool(name, default=False):
    val = os.environ.get(name)
    if val is None:
        return default
    return val.strip().lower() in ("1", "true", "yes", "on")


SECRET_KEY = os.environ.get(
    "SECRET_KEY",
    "django-insecure-CHANGE-ME-in-production-please-!!!",
)

DEBUG = env_bool("DEBUG", True)

ALLOWED_HOSTS = [
    h.strip() for h in os.environ.get("ALLOWED_HOSTS", "*").split(",") if h.strip()
]

CSRF_TRUSTED_ORIGINS = [
    o.strip() for o in os.environ.get("CSRF_TRUSTED_ORIGINS", "").split(",") if o.strip()
]

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.humanize",

    # تطبيقات النظام
    "core",
    "accounts",
    "locations",
    "workforce",
    "assets",
    "tickets",
    "maintenance",
    "inventory",
    "custody",
    "reports",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.locale.LocaleMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "cmms.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "core.context_processors.branding",
            ],
        },
    },
]

WSGI_APPLICATION = "cmms.wsgi.application"
ASGI_APPLICATION = "cmms.asgi.application"

# ---------------------------------------------------------------------------
# قاعدة البيانات: PostgreSQL افتراضيًا في الإنتاج (docker-compose)،
# مع رجوع تلقائي إلى SQLite عند عدم توفر متغيرات PostgreSQL (للتجربة السريعة محليًا)
# ---------------------------------------------------------------------------
DB_ENGINE = os.environ.get("DB_ENGINE", "sqlite").strip().lower()

if DB_ENGINE == "postgres":
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": os.environ.get("DB_NAME", "cmms"),
            "USER": os.environ.get("DB_USER", "cmms"),
            "PASSWORD": os.environ.get("DB_PASSWORD", "cmms"),
            "HOST": os.environ.get("DB_HOST", "db"),
            "PORT": os.environ.get("DB_PORT", "5432"),
            "CONN_MAX_AGE": 60,
            # مهلة اتصال قصيرة حتى يفشل الاتصال بسرعة وبرسالة خطأ واضحة
            # بدلاً من التعليق إلى ما لا نهاية عند تعذر الوصول لقاعدة البيانات
            "OPTIONS": {"connect_timeout": 5},
        }
    }
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
        }
    }

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator", "OPTIONS": {"min_length": 8}},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

AUTH_USER_MODEL = "accounts.User"
LOGIN_URL = "login"
LOGIN_REDIRECT_URL = "dashboard"
LOGOUT_REDIRECT_URL = "login"

# ---------------------------------------------------------------------------
# اللغة والمنطقة الزمنية - عربي / اتجاه من اليمين لليسار كلغة أساسية
# ---------------------------------------------------------------------------
LANGUAGE_CODE = "ar"
LANGUAGES = [("ar", "العربية")]
TIME_ZONE = "Asia/Riyadh"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"
# يُستخدم التخزين المضغوط بالبصمة (Manifest) فقط في الإنتاج (بعد تشغيل collectstatic)
# حتى لا تفشل صفحات الموقع أثناء التطوير المحلي السريع قبل تشغيل collectstatic
if not DEBUG:
    STATICFILES_STORAGE = "whitenoise.storage.CompressedManifestStaticFilesStorage"

MEDIA_URL = "media/"
MEDIA_ROOT = BASE_DIR / "media"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# ---------------------------------------------------------------------------
# البريد الإلكتروني للإشعارات - يعمل افتراضيًا كطباعة في السجل (Console)
# حتى يتم تزويد بيانات SMTP حقيقية عبر متغيرات البيئة لاحقًا (تفعيل حقيقي)
# ---------------------------------------------------------------------------
if os.environ.get("EMAIL_HOST"):
    EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
    EMAIL_HOST = os.environ.get("EMAIL_HOST")
    EMAIL_PORT = int(os.environ.get("EMAIL_PORT", "587"))
    EMAIL_HOST_USER = os.environ.get("EMAIL_HOST_USER", "")
    EMAIL_HOST_PASSWORD = os.environ.get("EMAIL_HOST_PASSWORD", "")
    EMAIL_USE_TLS = env_bool("EMAIL_USE_TLS", True)
else:
    EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"

DEFAULT_FROM_EMAIL = os.environ.get("DEFAULT_FROM_EMAIL", "cmms@nufooth.local")

# قائمة بريد المسؤولين لاستقبال إشعارات التذاكر الجديدة/التنبيهات
ADMIN_NOTIFICATION_EMAILS = [
    e.strip() for e in os.environ.get("ADMIN_NOTIFICATION_EMAILS", "").split(",") if e.strip()
]

# عدد الأيام قبل استحقاق الصيانة الوقائية لبدء التنبيه
PM_ALERT_LEAD_DAYS = int(os.environ.get("PM_ALERT_LEAD_DAYS", "3"))

# اسم الشركة وقيمة العهدة الافتراضية - تستخدم في القوالب والسندات المطبوعة
COMPANY_NAME = os.environ.get("COMPANY_NAME", "شركة نفوذ للمنتجات الغذائية")
DEFAULT_CUSTODY_AMOUNT = os.environ.get("DEFAULT_CUSTODY_AMOUNT", "10000")

SESSION_COOKIE_AGE = 60 * 60 * 12  # 12 ساعة
X_FRAME_OPTIONS = "SAMEORIGIN"
