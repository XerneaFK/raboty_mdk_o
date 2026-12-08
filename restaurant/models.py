"""Модели предметной области «Ресторан» (вариант 8).

Сущности:
    Category    — категория блюда (закуски, горячее, напитки, десерты);
    Dish        — блюдо меню;
    DiningTable — столик в зале;
    Order       — заказ гостя;
    OrderItem   — позиция заказа (связующая таблица «блюдо — заказ»).

Связи:
    Category    1:N Dish            (одна категория — много блюд);
    DiningTable 1:N Order           (за столиком может быть много заказов);
    Order       1:N OrderItem       (в заказе много позиций);
    Dish        M:N Order           (через OrderItem).
"""
from django.db import models


class Category(models.Model):
    """Категория блюда: закуски, горячее, напитки и т. п."""

    name = models.CharField("Название", max_length=100, unique=True)

    class Meta:
        verbose_name = "Категория"
        verbose_name_plural = "Категории"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Dish(models.Model):
    """Блюдо из меню ресторана."""

    name = models.CharField("Название", max_length=100)
    price = models.DecimalField("Цена, ₽", max_digits=8, decimal_places=2)
    weight = models.PositiveIntegerField("Вес, г")
    description = models.TextField("Описание", blank=True)
    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,  # нельзя удалить категорию, пока в ней есть блюда
        related_name="dishes",
        verbose_name="Категория",
    )
    # Доступно ли блюдо в меню (снятые с меню не показываются гостям).
    is_available = models.BooleanField("Доступно в меню", default=True)
    # Дата добавления заполняется автоматически и в формах не редактируется.
    created_at = models.DateTimeField("Дата добавления", auto_now_add=True)

    class Meta:
        verbose_name = "Блюдо"
        verbose_name_plural = "Блюда"
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.weight} г)"


class DiningTable(models.Model):
    """Столик в зале ресторана."""

    STATUS_FREE = "Свободен"
    STATUS_BUSY = "Занят"
    STATUS_CHOICES = [
        (STATUS_FREE, "Свободен"),
        (STATUS_BUSY, "Занят"),
    ]

    number = models.PositiveIntegerField("Номер столика", unique=True)
    seats = models.PositiveIntegerField("Количество мест")
    status = models.CharField(
        "Статус",
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_FREE,
    )

    class Meta:
        verbose_name = "Столик"
        verbose_name_plural = "Столики"
        ordering = ["number"]

    def __str__(self):
        return f"Столик №{self.number}"

    @property
    def is_free(self):
        """Свободен ли столик в данный момент."""
        return self.status == self.STATUS_FREE


class Order(models.Model):
    """Заказ, оформленный на конкретный столик."""

    STATUS_NEW = "Новый"
    STATUS_COOKING = "Готовится"
    STATUS_DONE = "Выполнен"
    STATUS_CHOICES = [
        (STATUS_NEW, "Новый"),
        (STATUS_COOKING, "Готовится"),
        (STATUS_DONE, "Выполнен"),
    ]

    table = models.ForeignKey(
        DiningTable,
        on_delete=models.PROTECT,
        related_name="orders",
        verbose_name="Столик",
    )
    date = models.DateTimeField("Дата", auto_now_add=True)
    status = models.CharField(
        "Статус",
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_NEW,
    )
    total = models.DecimalField("Сумма, ₽", max_digits=10, decimal_places=2, default=0)

    class Meta:
        verbose_name = "Заказ"
        verbose_name_plural = "Заказы"
        ordering = ["-date"]

    def __str__(self):
        return f"Заказ №{self.pk} (столик №{self.table.number})"

    def recalculate_total(self):
        """Пересчитывает сумму заказа по его позициям."""
        self.total = sum(item.total for item in self.items.all())
        self.save(update_fields=["total"])
        return self.total


class OrderItem(models.Model):
    """Позиция заказа: какое блюдо и в каком количестве."""

    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,  # удалили заказ — удалились его позиции
        related_name="items",
        verbose_name="Заказ",
    )
    dish = models.ForeignKey(
        Dish,
        on_delete=models.PROTECT,
        related_name="order_items",
        verbose_name="Блюдо",
    )
    quantity = models.PositiveIntegerField("Количество", default=1)

    class Meta:
        verbose_name = "Позиция заказа"
        verbose_name_plural = "Позиции заказа"

    def __str__(self):
        return f"{self.dish} × {self.quantity}"

    @property
    def total(self):
        """Стоимость позиции: цена блюда × количество."""
        return self.dish.price * self.quantity
