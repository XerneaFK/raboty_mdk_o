"""Маршруты приложения restaurant (меню блюд).

Префикс /menu/ подключается в корневом urls.py через include().
"""
from django.urls import path

from .views import DishCreateView, DishDetailView, DishListView

app_name = "restaurant"

urlpatterns = [
    # /menu/ — список блюд с поиском, фильтром и пагинацией
    path("", DishListView.as_view(), name="dish_list"),
    # /menu/new/ — добавление нового блюда (GET — форма, POST — сохранение)
    path("new/", DishCreateView.as_view(), name="dish_create"),
    # /menu/<pk>/ — карточка блюда
    path("<int:pk>/", DishDetailView.as_view(), name="dish_detail"),
]
