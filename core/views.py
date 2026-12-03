"""Представления приложения core.

HomeView — главная страница ресторана;
StatsView — статистика по меню, заказам и столикам.
"""
from django.db.models import Avg, Count, Sum
from django.views.generic import TemplateView

from restaurant.models import Category, DiningTable, Dish, Order


class HomeView(TemplateView):
    """Главная страница: приветствие и краткая сводка."""

    template_name = "core/home.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["categories"] = Category.objects.all()
        context["dishes_count"] = Dish.objects.count()
        context["tables_count"] = DiningTable.objects.count()
        context["free_tables_count"] = DiningTable.objects.filter(
            status=DiningTable.STATUS_FREE
        ).count()
        return context


class StatsView(TemplateView):
    """Статистика: сводные карточки и таблицы по категориям и столикам."""

    template_name = "core/stats.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # annotate() добавляет к каждой категории количество её блюд.
        context["categories"] = (
            Category.objects.annotate(dishes_count=Count("dishes"))
            .order_by("-dishes_count", "name")
        )
        context["dishes_count"] = Dish.objects.count()
        context["orders_count"] = Order.objects.count()
        context["avg_price"] = Dish.objects.aggregate(avg=Avg("price"))["avg"] or 0
        context["revenue"] = Order.objects.aggregate(total=Sum("total"))["total"] or 0
        context["cheapest"] = Dish.objects.order_by("price").first()
        context["most_expensive"] = Dish.objects.order_by("-price").first()
        context["tables"] = (
            DiningTable.objects.annotate(orders_count=Count("orders"))
            .order_by("number")
        )
        return context
