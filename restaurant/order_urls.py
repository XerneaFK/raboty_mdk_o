"""Маршруты оформления заказов.

Вынесены в отдельный модуль, чтобы у заказов был собственный
префикс /orders/ и собственное пространство имён "orders".
"""
from django.urls import path

from .views import OrderCreateView, OrderDetailView

app_name = "orders"

urlpatterns = [
    # /orders/create/ — оформление заказа (GET — форма, POST — сохранение)
    path("create/", OrderCreateView.as_view(), name="order_create"),
    # /orders/<pk>/ — карточка созданного заказа
    path("<int:pk>/", OrderDetailView.as_view(), name="order_success"),
]
