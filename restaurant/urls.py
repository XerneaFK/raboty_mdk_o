"""Маршруты приложения restaurant (меню блюд).

Префикс /menu/ подключается в корневом urls.py через include().
"""
from django.urls import path

from .views import (
    DishCreateView,
    DishDeleteView,
    DishDetailView,
    DishListView,
    DishUpdateView,
)

app_name = "restaurant"

urlpatterns = [
    # /menu/ — список блюд с фильтрацией и пагинацией
    path("", DishListView.as_view(), name="dish_list"),
    # /menu/new/ — добавление блюда (GET — форма, POST — сохранение)
    path("new/", DishCreateView.as_view(), name="dish_create"),
    # /menu/<pk>/edit/ — редактирование блюда
    path("<int:pk>/edit/", DishUpdateView.as_view(), name="dish_edit"),
    # /menu/<pk>/delete/ — удаление блюда с подтверждением
    path("<int:pk>/delete/", DishDeleteView.as_view(), name="dish_delete"),
    # /menu/<pk>/ — карточка блюда
    path("<int:pk>/", DishDetailView.as_view(), name="dish_detail"),
]
