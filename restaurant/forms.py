"""Формы приложения restaurant.

DishForm  — ModelForm для добавления блюда (DishCreateView);
OrderForm — обычная Form для оформления заказа (OrderCreateView).

Валидация выполняется на уровне формы: и типы полей, и бизнес-правила
(цена больше нуля, вес в разумных пределах, количество от 1 до 50 и т. д.).
"""
from django import forms

from .models import DiningTable, Dish


class DishForm(forms.ModelForm):
    """Форма добавления блюда в меню."""

    class Meta:
        model = Dish
        fields = ["name", "category", "price", "weight", "description"]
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
        }
        labels = {
            "name": "Название блюда",
            "category": "Категория",
            "price": "Цена, ₽",
            "weight": "Вес порции, г",
            "description": "Описание",
        }
        help_texts = {
            "price": "Например: 450.00",
            "weight": "От 10 до 5000 граммов",
            "description": "Необязательное поле",
        }

    def clean_name(self):
        """Название не короче двух символов и не должно повторяться."""
        name = self.cleaned_data["name"].strip()
        if len(name) < 2:
            raise forms.ValidationError(
                "Название должно содержать минимум 2 символа."
            )
        # Проверка уникальности: в модели unique=True нет, проверяем вручную.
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

    def clean_weight(self):
        """Вес порции — в разумных пределах."""
        weight = self.cleaned_data["weight"]
        if weight < 10:
            raise forms.ValidationError("Вес порции не может быть меньше 10 г.")
        if weight > 5000:
            raise forms.ValidationError("Вес порции не может быть больше 5000 г.")
        return weight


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
        # и только существующие блюда.
        self.fields["table"].queryset = DiningTable.objects.filter(
            status=DiningTable.STATUS_FREE
        ).order_by("number")
        self.fields["dish"].queryset = (
            Dish.objects.select_related("category").order_by("category__name", "name")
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
