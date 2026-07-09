from config.api import REST_FRAMEWORK, SPECTACULAR_SETTINGS
from config.database import database_settings
from config.env import BASE_DIR, env_bool, env_csv, env_float, env_int, env_str


SECRET_KEY = env_str("DJANGO_SECRET_KEY", "dev-only-secret-key")
DEBUG = env_bool("DJANGO_DEBUG", True)
ALLOWED_HOSTS = env_csv("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1,testserver")

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "rest_framework",
    "drf_spectacular",
    "apps.core",
    "apps.webstates",
    "apps.comparisons",
    "apps.quality",
    "detector",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

DATABASES = database_settings(BASE_DIR)

LANGUAGE_CODE = "en-us"
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
MEDIA_URL = "media/"
MEDIA_ROOT = BASE_DIR / "media"
SVM_CLASSIFIER_MODEL_PATH = BASE_DIR / "artifacts" / "models" / "svm_classifier_v3.joblib"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

CAPTURE_TIMEOUT_MS = env_int("CAPTURE_TIMEOUT_MS", 15000)
ALLOW_LOCAL_CAPTURE = env_bool("ALLOW_LOCAL_CAPTURE", False)
BASELINE_CLONE_THRESHOLD = env_float("BASELINE_CLONE_THRESHOLD", 0.95)
BASELINE_NEAR_DUPLICATE_THRESHOLD = env_float("BASELINE_NEAR_DUPLICATE_THRESHOLD", 0.75)
VOLATILE_DOM_ATTRIBUTES = env_csv(
    "VOLATILE_DOM_ATTRIBUTES",
    "id,class,style,data-reactid,data-testid,aria-describedby",
)

TK_LAMBDA = env_float("TK_LAMBDA", 0.4)
TK_MU = env_float("TK_MU", 0.4)
TK_WEIGHTS_RAW = env_str("TK_WEIGHTS", "stk=0.33,sstk=0.33,ptk=0.34")
TK_WEIGHTS = {
    item.split("=")[0].strip(): float(item.split("=")[1].strip())
    for item in TK_WEIGHTS_RAW.split(",")
}
