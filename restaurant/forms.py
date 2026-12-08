"""Формы приложения restaurant.

DishForm        — ModelForm для создания и редактирования блюда (POST);
DishFilterForm  — обычная Form для фильтрации списка блюд (GET);
OrderForm       — Form для оформления заказа (POST).

Валидация выполняется на уровне формы: проверка отдельных полей
(clean_<field>) и кросс-полевые проверки (clean).
"""
from django import forms

from .models import Category, DiningTable, Dish


class DishForm(forms.ModelForm):
    """Форма создания и редактирования блюда."""

    class Meta:
        model = Dish
        # fields ограничивает набор полей: created_at в форму не попадает,
        # его значение проставляет сама модель (auto_now_add=True).
        fields = ["name", "category", "price", "weight", "description", "is_available"]
        widgets = {
            "name": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Например, Паста карбонара",
                    "autofocus": True,
                }
            ),
            "category": forms.Select(attrs={"class": "form-select"}),
            "price": forms.NumberInput(
                attrs={"class": "form-control", "step": "0.01", "min": "0"}
            ),
            "weight": forms.NumberInput(
                attrs={"class": "form-control", "min": "1", "max": "5000"}
            ),
            "description": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 3,
                    "placeholder": "Краткое описание блюда",
                }
            ),
            "is_available": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }
        labels = {
            "name": "Название блюда",
            "category": "Категория",
            "price": "Цена, ₽",
            "weight": "Вес порции, г",
            "description": "Описание",
            "is_available": "Доступно в меню",
        }
        help_texts = {
            "price": "Например: 450.00",
            "weight": "От 10 до 5000 граммов",
            "description": "Необязательное поле",
            "is_available": "Снимите галочку, чтобы убрать блюдо из меню",
        }

    def clean_name(self):
        """Название не короче двух символов и не должно повторяться."""
        name = self.cleaned_data["name"].strip()
        if len(name) < 2:
            raise forms.ValidationError("Название должно содержать минимум 2 символа.")
        duplicates = Dish.objects.filter(name__iexact=name)
        if self.instance.pk:
            duplicates = duplicates.exclude(pk=self.instance.pk)
        if duplicates.exists():
            raise forms.ValidationError("Блюдо с таким названием уже есть в меню.")
        return name

    def clean_price(self):
        """Цена должна быть положительной и не слишком большой."""
        price = self.cleaned_data["price"]
        if price <= 0:
            raise forms.ValidationError("Цена должна быть больше нуля.")
        if price > 100000:
            raise forms.ValidationError("Цена слишком большая (максимум 100 000 ₽).")
        return price

    def clean(self):
        """Кросс-полевая проверка: категория и вес порции.

        Ошибка добавляется к конкретному полю через add_error, поэтому
        в шаблоне она выводится рядом с полем «Вес порции».
        """
        cleaned_data = super().clean()
        category = cleaned_data.get("category")
        weight = cleaned_data.get("weight")

        if category and weight:
            if category.name == "Напитки" and weight > 1000:
                self.add_error(
                    "weight",
                    "Напиток не может весить больше 1000 г.",
                )
            if category.name in ("Горячее", "Супы") and weight < 100:
                self.add_error(
                    "weight",
                    "Порция горячего блюда или супа должна быть не меньше 100 г.",
                )
        return cleaned_data


class DishFilterForm(forms.Form):
    """GET-форма фильтрации списка блюд.

    Это обычная forms.Form, а не ModelForm: форма ничего не сохраняет,
    она только собирает параметры фильтра из адресной строки.
    Все поля необязательные, пустые значения при фильтрации игнорируются.
    """

    ORDERING_CHOICES = [
        ("", "По умолчанию"),
        ("name", "Название: А → Я"),
        ("-name", "Название: Я → А"),
        ("price", "Цена: по возрастанию"),
        ("-price", "Цена: по убыванию"),
        ("-created_at", "Сначала новые"),
    ]
    AVAILABILITY_CHOICES = [
        ("", "Все блюда"),
        ("1", "Только доступные"),
        ("0", "Снятые с меню"),
    ]

    q = forms.CharField(
        label="Поиск по названию и описанию",
        required=False,
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "Например, паста или сливки",
            }
        ),
    )
    category = forms.ModelChoiceField(
        label="Категория",
        queryset=Category.objects.all(),
        required=False,
        empty_label="Все категории",
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    price_from = forms.DecimalField(
        label="Цена от",
        required=False,
        min_value=0,
        widget=forms.NumberInput(
            attrs={"class": "form-control", "step": "0.01", "min": "0"}
        ),
    )
    price_to = forms.DecimalField(
        label="Цена до",
        required=False,
        min_value=0,
        widget=forms.NumberInput(
            attrs={"class": "form-control", "step": "0.01", "min": "0"}
        ),
    )
    is_available = forms.ChoiceField(
        label="Наличие",
        required=False,
        choices=AVAILABILITY_CHOICES,
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    ordering = forms.ChoiceField(
        label="Сортировка",
        required=False,
        choices=ORDERING_CHOICES,
        widget=forms.Select(attrs={"class": "form-select"}),
    )

    def clean(self):
        """Кросс-полевая проверка ценового диапазона."""
        cleaned_data = super().clean()
        price_from = cleaned_data.get("price_from")
        price_to = cleaned_data.get("price_to")
        if price_from is not None and price_to is not None and price_from > price_to:
            self.add_error(
                "price_to",
                "Верхняя граница цены не может быть меньше нижней.",
            )
        return cleaned_data

    def has_filters(self):
        """Есть ли хотя бы один заполненный параметр фильтра."""
        if not self.is_bound or not self.is_valid():
            return False
        return any(
            value not in (None, "", [])
            for value in self.cleaned_data.values()
        )


class OrderForm(forms.Form):
    """Форма оформления заказа: свободный столик, блюдо и количество."""

    table = forms.ModelChoiceField(
        queryset=DiningTable.objects.none(),
        label="Столик",
        empty_label="— выберите столик —",
        widget=forms.Select(attrs={"class": "form-select"}),
        error_messages={"required": "Выберите столик."},
    )
    dish = forms.ModelChoiceField(
        queryset=Dish.objects.none(),
        label="Блюдо",
        empty_label="— выберите блюдо —",
        widget=forms.Select(attrs={"class": "form-select"}),
        error_messages={"required": "Выберите блюдо."},
    )
    quantity = forms.IntegerField(
        label="Количество порций",
        min_value=1,
        max_value=50,
        initial=1,
        widget=forms.NumberInput(
            attrs={"class": "form-control", "min": 1, "max": 50, "step": 1}
        ),
        error_messages={
            "required": "Укажите количество порций.",
            "invalid": "Количество должно быть целым числом.",
            "min_value": "Количество должно быть не меньше 1.",
            "max_value": "Количество должно быть не больше 50.",
        },
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # В выпадающий список попадают только свободные столики
        # и только доступные блюда.
        self.fields["table"].queryset = DiningTable.objects.filter(
            status=DiningTable.STATUS_FREE
        ).order_by("number")
        self.fields["dish"].queryset = (
            Dish.objects.filter(is_available=True)
            .select_related("category")
            .order_by("category__name", "name")
        )

    def clean(self):
        """Дополнительная проверка: столик всё ещё свободен."""
        cleaned_data = super().clean()
        table = cleaned_data.get("table")
        if table is not None and table.status != DiningTable.STATUS_FREE:
            self.add_error(
                "table",
                "Этот столик только что заняли. Выберите другой.",
            )
        return cleaned_data
