import os
from pathlib import Path
from datetime import timedelta


BASE_DIR = Path(__file__).resolve().parent.parent

# helpers
def env_list(name, default=""):
    v = os.getenv(name, default)
    return [s.strip() for s in v.split(",") if s.strip()]

SECRET_KEY = os.getenv("SECRET_KEY", "dev-key")
DEBUG = os.getenv("DEBUG", "0") == "1"
ALLOWED_HOSTS = env_list("ALLOWED_HOSTS", "localhost,127.0.0.1")

INSTALLED_APPS = [
    "corsheaders",
    "django.contrib.admin","django.contrib.auth","django.contrib.contenttypes",
    "django.contrib.sessions","django.contrib.messages","django.contrib.staticfiles",
    "django.contrib.gis","django.contrib.postgres",
    "rest_framework","rest_framework.authtoken","drf_spectacular",
    "leaflet","rest_framework_gis","django_filters",
    "accounts","flats",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.middleware.gzip.GZipMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    # i18n: enable Uzbek/Russian localization
    "django.middleware.locale.LocaleMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.http.ConditionalGetMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "renthub.urls"
TEMPLATES = [{
    "BACKEND":"django.template.backends.django.DjangoTemplates","DIRS":[],
    "APP_DIRS":True,"OPTIONS":{"context_processors":[
        "django.template.context_processors.debug",
        "django.template.context_processors.request",
        "django.contrib.auth.context_processors.auth",
        "django.contrib.messages.context_processors.messages"]}}
]
WSGI_APPLICATION = "renthub.wsgi.application"

# i18n / l10n
LANGUAGE_CODE = os.getenv("LANGUAGE_CODE", "uz")  # default Uzbek
LANGUAGES = [
    ("uz", "Uzbek"),
    ("ru", "Russian"),
    ("en", "English"),
]
LOCALE_PATHS = [BASE_DIR / "locale"]
TIME_ZONE = os.getenv("TIME_ZONE","Asia/Tashkent")
USE_TZ = True
USE_I18N = True

DATABASES = {
    "default": {
        "ENGINE": "django.contrib.gis.db.backends.postgis",
        "NAME": os.getenv("DB_NAME"),
        "USER": os.getenv("DB_USER"),
        "PASSWORD": os.getenv("DB_PASSWORD"),
        "HOST": os.getenv("DB_HOST","db"),
        "PORT": os.getenv("DB_PORT","5432"),
    }
}

STATIC_URL = "/static/"
#STATIC_ROOT = Path(BASE_DIR).parent / "static"   # <- repo_root/static

MEDIA_URL  = "/media/"
#MEDIA_ROOT = Path(BASE_DIR).parent / "media"     # <- repo_root/media

STATIC_ROOT = Path("/app/static")
MEDIA_ROOT  = Path("/app/media")

# --- CORS ---
# Allow-all toggle from .env (accepts 1/true/yes/on/*)
_CORS_ALL = os.getenv("CORS_ALLOW_ALL_ORIGINS", "").strip().lower() in {"1", "true", "yes", "on", "*"}

# When allow-all is ON, you cannot use credentials with wildcard origins.
CORS_ALLOW_ALL_ORIGINS = _CORS_ALL
CORS_ALLOW_CREDENTIALS = os.getenv("CORS_ALLOW_CREDENTIALS", "false").strip().lower() in {"1", "true", "yes", "on"}

# If not allow-all, use the explicit list from .env as before
if not CORS_ALLOW_ALL_ORIGINS:
    CORS_ALLOWED_ORIGINS = [s.strip() for s in os.getenv("CORS_ALLOWED_ORIGINS", "").split(",") if s.strip()]

# Optional convenience (only applied if provided in .env)
if os.getenv("CORS_ALLOW_HEADERS"):
    CORS_ALLOW_HEADERS = [h.strip() for h in os.getenv("CORS_ALLOW_HEADERS").split(",") if h.strip()]

if os.getenv("CORS_ALLOW_METHODS"):
    CORS_ALLOW_METHODS = [m.strip() for m in os.getenv("CORS_ALLOW_METHODS").split(",") if m.strip()]


CSRF_TRUSTED_ORIGINS = env_list("CSRF_TRUSTED_ORIGINS") or [
    "http://localhost:8000","http://127.0.0.1:8000"
]
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

CACHES = {
    "default": {
        "BACKEND": "django_redis.cache.RedisCache",
        "LOCATION": os.getenv("REDIS_URL","redis://redis:6379/1"),
        "OPTIONS": {"CLIENT_CLASS": "django_redis.client.DefaultClient"},
        "TIMEOUT": 300,
    }
}

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": (
        "rest_framework_simplejwt.authentication.JWTAuthentication",
    ),
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
    "DEFAULT_FILTER_BACKENDS": (
        "django_filters.rest_framework.DjangoFilterBackend",
        "rest_framework.filters.OrderingFilter",
        "rest_framework.filters.SearchFilter",
    ),
    "DEFAULT_PAGINATION_CLASS": "flats.pagination.DefaultPagination",
    "PAGE_SIZE": 12,
}

SPECTACULAR_SETTINGS = {
    "TITLE": "QulayJoy Student Rent API",
    "DESCRIPTION": "Apartments for students (Tashkent + regions). Role-aware auth (renter/landlord), subscriptions, maps, metros, amenities.",
    "VERSION": "1.3.0",
    "SERVERS": [
        {"url": "https://api.qulayjoy.uz", "description": "Production"},
        {"url": "http://localhost:8000", "description": "Local Dev"},
    ],
    "SWAGGER_UI_SETTINGS": {
        "persistAuthorization": True,
        "displayRequestDuration": True,
        "filter": True,
    },
    "REDOC_UI_SETTINGS": {"expandResponses": "200,201,400,401,403"},
    # JWT bearer
    "COMPONENTS": {
        "securitySchemes": {
            "JWTAuth": {"type": "http", "scheme": "bearer", "bearerFormat": "JWT"}
        }
    },
    # apply JWT globally (public endpoints override with empty security)
    "SECURITY": [{"JWTAuth": []}],
    "COMPONENT_SPLIT_REQUEST": True,
    "SORT_OPERATIONS": True,
}

LEAFLET_CONFIG = {
    "DEFAULT_CENTER": (41.3111, 69.2797),
    "DEFAULT_ZOOM": 12,
    "MIN_ZOOM": 3, "MAX_ZOOM": 20
}

# External routing (walking) provider
ORS_API_KEY = os.getenv("ORS_API_KEY", "").strip()

OVERPASS_API_URL = os.getenv("OVERPASS_API_URL", "https://overpass-api.de/api/interpreter")

# External auth (already had CLIENT_ID before; add SECRET + REDIRECT)
GOOGLE_OAUTH_CLIENT_ID = os.getenv("GOOGLE_OAUTH_CLIENT_ID", "").strip()
GOOGLE_OAUTH_CLIENT_SECRET = os.getenv("GOOGLE_OAUTH_CLIENT_SECRET", "").strip()
GOOGLE_OAUTH_REDIRECT_URI = os.getenv("GOOGLE_OAUTH_REDIRECT_URI", "").strip()



INSTALLED_APPS += ["payments"]  # new app

# Payment providers (env-configured)
CLICK = {
    "MERCHANT_ID": os.getenv("CLICK_MERCHANT_ID", ""),
    "SERVICE_ID": os.getenv("CLICK_SERVICE_ID", ""),
    "SECRET_KEY": os.getenv("CLICK_SECRET_KEY", ""),
    "RETURN_URL": os.getenv("CLICK_RETURN_URL", "https://api.qulayjoy.uz/payments/click/return/"),
}
PAYME = {
    "MERCHANT_ID": os.getenv("PAYME_MERCHANT_ID", ""),   # a.k.a. key id
    "SECRET_KEY": os.getenv("PAYME_SECRET_KEY", ""),     # secret key string
    "BASE_URL": os.getenv("PAYME_BASE_URL", "https://checkout.test.paycom.uz/api"),
    "CHECKOUT_HOST": os.getenv("PAYME_CHECKOUT_HOST", "https://checkout.paycom.uz"),
    "RETURN_URL": os.getenv("PAYME_RETURN_URL", "https://api.qulayjoy.uz/payments/payme/return/"),
}
PAYLOV = {
    "BASE_URL": os.getenv("PAYLOV_BASE_URL", ""),        # provided by Paylov manager
    "MERCHANT_ID": os.getenv("PAYLOV_MERCHANT_ID", ""),
    "SECRET": os.getenv("PAYLOV_SECRET", ""),
    "RETURN_URL": os.getenv("PAYLOV_RETURN_URL", "https://api.qulayjoy.uz/payments/paylov/return/"),
}

# For building absolute URLs in Swagger examples
PUBLIC_BASE_URL = os.getenv("PUBLIC_BASE_URL", "https://api.qulayjoy.uz")

SPECTACULAR_SETTINGS["TAGS"] = [
    {"name": "payments", "description": "Subscription checkout & provider webhooks"},
]

SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(days=1),   # <-- 24 hours
    "REFRESH_TOKEN_LIFETIME": timedelta(days=30), # keep refresh long (adjust if you want)
    "ROTATE_REFRESH_TOKENS": False,
    "BLACKLIST_AFTER_ROTATION": True,
    "AUTH_HEADER_TYPES": ("Bearer",),
}
