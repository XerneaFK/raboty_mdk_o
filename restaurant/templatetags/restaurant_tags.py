"""Собственные шаблонные теги и фильтры приложения restaurant.

Использование в шаблоне:

    {% load restaurant_tags %}

    {% total_dishes %}              — simple tag, возвращает число
    {% free_tables %}               — simple tag, возвращает число
    {% average_price as avg %}      — simple tag с сохранением в переменную
    {% show_popular_dishes 5 %}     — inclusion tag, рендерит свой шаблон
    {% show_category_filter %}      — inclusion tag, работает с контекстом
    {{ dish.price|currency }}       — фильтр: 450.00 -> 450.00 ₽
    {{ dish.weight|weight_label }}  — фильтр: 250 -> «Средняя порция»
"""
from django import template
from django.db.models import Avg, Count

from restaurant.models import Category, Dish, DiningTable

register = template.Library()


# ---------------------------------------------------------------------------
# 1. Simple tags — вычисляют значение и возвращают его в шаблон
# ---------------------------------------------------------------------------
@register.simple_tag
def total_dishes():
    """Общее количество блюд в меню."""
    return Dish.objects.count()


@register.simple_tag
def free_tables():
    """Количество свободных столиков."""
    return DiningTable.objects.filter(status=DiningTable.STATUS_FREE).count()


@register.simple_tag
def average_price():
    """Средняя цена блюда по всему меню."""
    result = Dish.objects.aggregate(avg=Avg("price"))
    return result["avg"] or 0


# ---------------------------------------------------------------------------
# 2. Inclusion tags — рендерят отдельный шаблон и вставляют результат
# ---------------------------------------------------------------------------
@register.inclusion_tag("restaurant/tags/popular_dishes.html")
def show_popular_dishes(count=3):
    """Популярные блюда: чем чаще заказывали, тем выше в списке."""
    dishes = (
        Dish.objects.select_related("category")
        .annotate(orders_count=Count("order_items"))
        .order_by("-orders_count", "name")[:count]
    )
    return {"dishes": dishes}


@register.inclusion_tag("restaurant/tags/category_filter.html", takes_context=True)
def show_category_filter(context):
    """Боковой фильтр по категориям с подсветкой выбранной."""
    return {
        "categories": Category.objects.annotate(
            dishes_count=Count("dishes")
        ).order_by("name"),
        "selected_category": context.get("selected_category", ""),
        "request": context["request"],
    }


# ---------------------------------------------------------------------------
# 3. Фильтры — преобразуют значение перед выводом
# ---------------------------------------------------------------------------
@register.filter
def currency(value):
    """Форматирует число как цену: 1250.5 -> «1 250.50 ₽»."""
    try:
        formatted = f"{float(value):,.2f}".replace(",", " ")
        return f"{formatted} ₽"
    except (TypeError, ValueError):
        return value


@register.filter
def weight_label(value):
    """Текстовое описание размера порции по весу."""
    try:
        weight = int(value)
    except (TypeError, ValueError):
        return ""
    if weight < 200:
        return "Небольшая порция"
    if weight < 350:
        return "Средняя порция"
    return "Большая порция"


@register.filter
def status_color(value):
    """CSS-класс Bootstrap по статусу заказа или столика."""
    mapping = {
        "Свободен": "success",
        "Занят": "danger",
        "Новый": "primary",
        "Готовится": "warning",
        "Выполнен": "secondary",
    }
    return mapping.get(value, "secondary")
