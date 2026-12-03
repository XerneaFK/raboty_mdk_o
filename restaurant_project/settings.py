"""Настройки проекта «Ресторан» (вариант 8).

Практические занятия №5-6: модели и разбиение проекта на приложения.
Практические занятия №7-8: маршрутизация, представления, формы,
классовые представления (CBV), собственные шаблонные теги и Bootstrap.
"""
from pathlib import Path

# Корневой каталог проекта (папка, в которой лежит manage.py).
BASE_DIR = Path(__file__).resolve().parent.parent

# Учебный ключ: для настоящего сайта так делать нельзя.
SECRET_KEY = "django-insecure-local-student-project-key"

# DEBUG=True нужен, чтобы видеть подробные страницы ошибок при отладке.
DEBUG = True

ALLOWED_HOSTS = ["127.0.0.1", "localhost"]

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # Собственные приложения проекта.
    "core",        # главная страница, статистика, общие шаблоны
    "restaurant",  # меню, блюда, столики, заказы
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

ROOT_URLCONF = "restaurant_project.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        # Общий каталог шаблонов проекта: там лежит base.html.
        "DIRS": [BASE_DIR / "templates"],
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

WSGI_APPLICATION = "restaurant_project.wsgi.application"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}

AUTH_PASSWORD_VALIDATORS = []

# Русский язык интерфейса и московское время.
LANGUAGE_CODE = "ru-ru"
TIME_ZONE = "Europe/Moscow"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
