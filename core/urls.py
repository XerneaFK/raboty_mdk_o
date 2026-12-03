"""Маршруты приложения core: главная страница и статистика."""
from django.urls import path

from .views import HomeView, StatsView

app_name = "core"

urlpatterns = [
    # / — главная страница
    path("", HomeView.as_view(), name="home"),
    # /stats/ — статистика по меню и заказам
    path("stats/", StatsView.as_view(), name="stats"),
]
