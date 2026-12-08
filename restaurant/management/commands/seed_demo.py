"""Команда наполнения базы демонстрационными данными.

Запуск:

    python manage.py seed_demo

Повторный запуск не создаёт дубликатов: данные обновляются через
get_or_create().
"""
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.db import transaction

from restaurant.models import Category, DiningTable, Dish, Order, OrderItem

CATEGORIES = [
    "Закуски",
    "Салаты",
    "Супы",
    "Горячее",
    "Десерты",
    "Напитки",
]

# (название, категория, цена, вес, описание)
DISHES = [
    ("Брускетта с томатами", "Закуски", "290.00", 180, "Хрустящий багет, томаты черри, базилик, оливковое масло."),
    ("Сырная тарелка", "Закуски", "590.00", 320, "Пять видов сыра, мёд, орехи и виноград."),
    ("Цезарь с курицей", "Салаты", "450.00", 260, "Романо, курица гриль, пармезан, гренки, соус цезарь."),
    ("Греческий салат", "Салаты", "390.00", 240, "Огурец, томат, перец, фета, оливки, орегано."),
    ("Том-ям с креветками", "Супы", "590.00", 350, "Кокосовое молоко, креветки, шампиньоны, лемонграсс."),
    ("Крем-суп из тыквы", "Супы", "320.00", 300, "Тыква, сливки, имбирь, семечки тыквы."),
    ("Паста карбонара", "Горячее", "540.00", 320, "Спагетти, бекон, яичный желток, пармезан, перец."),
    ("Стейк рибай", "Горячее", "1490.00", 400, "Мраморная говядина, соль, перец, масло с травами."),
    ("Куриное филе на гриле", "Горячее", "620.00", 350, "Филе цыплёнка, овощи гриль, соус барбекю."),
    ("Тирамису", "Десерты", "380.00", 180, "Савоярди, маскарпоне, эспрессо, какао."),
    ("Чизкейк Нью-Йорк", "Десерты", "360.00", 200, "Классический чизкейк с ягодным соусом."),
    ("Лимонад домашний", "Напитки", "220.00", 400, "Лимон, мята, сироп, газированная вода."),
    ("Кофе латте", "Напитки", "260.00", 300, "Двойной эспрессо и взбитое молоко."),
    ("Чай облепиховый", "Напитки", "240.00", 350, "Облепиха, апельсин, мёд, чёрный чай."),
]

TABLES = [
    (1, 2), (2, 2), (3, 4), (4, 4),
    (5, 6), (6, 6), (7, 8), (8, 4),
]

# Блюда, которые временно сняты с меню (для демонстрации фильтра is_available).
UNAVAILABLE = {"Сырная тарелка", "Греческий салат", "Чай облепиховый"}


class Command(BaseCommand):
    help = "Заполняет базу демонстрационными категориями, блюдами и столиками."

    @transaction.atomic
    def handle(self, *args, **options):
        categories = {}
        for name in CATEGORIES:
            category, _ = Category.objects.get_or_create(name=name)
            categories[name] = category

        created_dishes = 0
        for name, category_name, price, weight, description in DISHES:
            _, created = Dish.objects.get_or_create(
                name=name,
                defaults={
                    "category": categories[category_name],
                    "price": Decimal(price),
                    "weight": weight,
                    "description": description,
                },
            )
            created_dishes += int(created)

        created_tables = 0
        for number, seats in TABLES:
            _, created = DiningTable.objects.get_or_create(
                number=number, defaults={"seats": seats}
            )
            created_tables += int(created)

        # Часть блюд снимаем с меню, чтобы работал фильтр по наличию.
        Dish.objects.filter(name__in=UNAVAILABLE).update(is_available=False)
        Dish.objects.exclude(name__in=UNAVAILABLE).update(is_available=True)

        # Несколько демонстрационных заказов, чтобы работали счётчики.
        if not Order.objects.exists():
            demo_orders = [
                (3, [("Паста карбонара", 2), ("Лимонад домашний", 2)]),
                (5, [("Стейк рибай", 1), ("Цезарь с курицей", 1), ("Тирамису", 2)]),
            ]
            for table_number, items in demo_orders:
                table = DiningTable.objects.get(number=table_number)
                order = Order.objects.create(table=table)
                total = Decimal("0")
                for dish_name, quantity in items:
                    dish = Dish.objects.get(name=dish_name)
                    OrderItem.objects.create(order=order, dish=dish, quantity=quantity)
                    total += dish.price * quantity
                order.total = total
                order.save(update_fields=["total"])
                table.status = DiningTable.STATUS_BUSY
                table.save(update_fields=["status"])

        self.stdout.write(self.style.SUCCESS(
            f"Готово: категорий — {len(CATEGORIES)}, "
            f"блюд — {Dish.objects.count()} (добавлено {created_dishes}), "
            f"столиков — {DiningTable.objects.count()} (добавлено {created_tables}), "
            f"заказов — {Order.objects.count()}."
        ))
