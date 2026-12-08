"""Настройка административной панели Django для приложения restaurant."""
from django.contrib import admin

from .models import Category, DiningTable, Dish, Order, OrderItem


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    """Категории блюд."""

    list_display = ("id", "name", "dishes_count", "available_count")
    search_fields = ("name",)
    ordering = ("name",)

    @admin.display(description="Блюд в категории")
    def dishes_count(self, obj):
        return obj.dishes.count()

    @admin.display(description="Из них доступно")
    def available_count(self, obj):
        return obj.dishes.filter(is_available=True).count()


class OrderItemInline(admin.TabularInline):
    """Позиции заказа редактируются прямо в карточке заказа."""

    model = OrderItem
    extra = 1
    autocomplete_fields = ("dish",)


@admin.register(Dish)
class DishAdmin(admin.ModelAdmin):
    """Блюда меню — главная модель проекта."""

    # Связанное поле выводится через двойное подчёркивание: category__name.
    list_display = (
        "name",
        "category_name",
        "price",
        "weight",
        "is_available",
        "created_at",
    )
    # Фильтры: булево поле, внешний ключ и дата.
    list_filter = ("is_available", "category", "created_at")
    search_fields = ("name", "description", "category__name")
    ordering = ("-created_at", "name")
    # Оптимизация: категория подтягивается одним JOIN-запросом.
    list_select_related = ("category",)
    # Переключать доступность можно прямо из списка.
    list_editable = ("is_available",)
    # Дата добавления заполняется автоматически, менять её нельзя.
    readonly_fields = ("created_at",)
    actions = ("make_available", "make_unavailable")

    # Поля сгруппированы по смыслу.
    fieldsets = (
        (
            "Основная информация",
            {"fields": ("name", "category", "price", "weight")},
        ),
        (
            "Описание",
            {"fields": ("description",)},
        ),
        (
            "Служебные поля",
            {
                "fields": ("is_available", "created_at"),
                "description": "Дата добавления проставляется автоматически "
                               "и недоступна для изменения.",
            },
        ),
    )

    @admin.display(description="Категория", ordering="category__name")
    def category_name(self, obj):
        """Название категории для колонки list_display."""
        return obj.category.name

    @admin.action(description="Отметить выбранные блюда как доступные")
    def make_available(self, request, queryset):
        updated = queryset.update(is_available=True)
        self.message_user(request, f"Отмечено доступными: {updated}.")

    @admin.action(description="Снять выбранные блюда с меню")
    def make_unavailable(self, request, queryset):
        updated = queryset.update(is_available=False)
        self.message_user(request, f"Снято с меню: {updated}.")


@admin.register(DiningTable)
class DiningTableAdmin(admin.ModelAdmin):
    """Столики в зале."""

    list_display = ("number", "seats", "status")
    list_filter = ("status", "seats")
    list_editable = ("status",)
    search_fields = ("number",)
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
    actions = ("mark_done",)

    @admin.action(description="Отметить выбранные заказы выполненными")
    def mark_done(self, request, queryset):
        updated = queryset.update(status=Order.STATUS_DONE)
        self.message_user(request, f"Отмечено выполненными: {updated}.")


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    """Позиции заказов (отдельный раздел админки)."""

    list_display = ("order", "dish", "quantity")
    list_filter = ("dish",)
    search_fields = ("order__id", "dish__name")
    autocomplete_fields = ("dish",)
