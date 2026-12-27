"""Django settings. rig.yaml describes each variable read here, so a value that
doesn't fit is refused before the app starts."""
import os
import secrets

# The app signs nothing, so a new key at every start is fine.
SECRET_KEY = secrets.token_urlsafe(50)

DEBUG = False
ALLOWED_HOSTS = ["*"]

INSTALLED_APPS = [
    "django.contrib.contenttypes",
    "django.contrib.staticfiles",
    "shortener",
]

MIDDLEWARE = [
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.middleware.common.CommonMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {"context_processors": []},
    },
]

WSGI_APPLICATION = "config.wsgi.application"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        # On the volume in rig.yaml, so a deploy leaves it alone.
        "NAME": "/home/developer/data/db.sqlite3",
    }
}

STATIC_URL = "/static/"
WHITENOISE_USE_FINDERS = True

DEFAULT_AUTO_FIELD = "django.db.models.AutoField"

APP_CONFIG = {
    "site_name": os.environ["SITE_NAME"],
    "default_redirect_url": os.environ["DEFAULT_REDIRECT_URL"],
    "max_links": int(os.environ["MAX_LINKS"]),
    "require_https": os.environ["REQUIRE_HTTPS"] == "true",
    "id_strategy": os.environ["ID_STRATEGY"],
}
