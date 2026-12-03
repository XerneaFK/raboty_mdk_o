"""Корневая маршрутизация проекта.

Здесь только три правила: админка, приложение restaurant (меню и заказы)
и приложение core (главная страница и статистика).
"""
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    # Административная панель Django.
    path("admin/", admin.site.urls),

    # Меню: /menu/, /menu/new/, /menu/<pk>/
    # Более конкретный префикс стоит выше общего "".
    path("menu/", include("restaurant.urls")),

    # Заказы: /orders/create/, /orders/<pk>/
    path("orders/", include("restaurant.order_urls")),

    # Главная страница и статистика: /, /stats/
    path("", include("core.urls")),
]
