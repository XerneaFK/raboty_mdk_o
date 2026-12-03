"""Настройка административной панели Django для приложения restaurant."""
from django.contrib import admin

from .models import Category, DiningTable, Dish, Order, OrderItem


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    """Категории блюд."""

    list_display = ("id", "name", "dishes_count")
    search_fields = ("name",)
    ordering = ("name",)

    @admin.display(description="Блюд в категории")
    def dishes_count(self, obj):
        return obj.dishes.count()


class OrderItemInline(admin.TabularInline):
    """Позиции заказа редактируются прямо в карточке заказа."""

    model = OrderItem
    extra = 1
    autocomplete_fields = ("dish",)


@admin.register(Dish)
class DishAdmin(admin.ModelAdmin):
    """Блюда меню."""

    list_display = ("name", "category", "price", "weight")
    list_filter = ("category",)
    search_fields = ("name", "description")
    list_select_related = ("category",)
    ordering = ("category", "name")


@admin.register(DiningTable)
class DiningTableAdmin(admin.ModelAdmin):
    """Столики в зале."""

    list_display = ("number", "seats", "status")
    list_filter = ("status", "seats")
    list_editable = ("status",)
    ordering = ("number",)


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    """Заказы гостей."""

    list_display = ("id", "table", "date", "status", "total")
    list_filter = ("status", "date")
    search_fields = ("id", "table__number")
    list_select_related = ("table",)
    inlines = (OrderItemInline,)
    date_hierarchy = "date"


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    """Позиции заказов (отдельный раздел админки)."""

    list_display = ("order", "dish", "quantity")
    list_filter = ("dish",)
    search_fields = ("order__id", "dish__name")
    autocomplete_fields = ("dish",)
