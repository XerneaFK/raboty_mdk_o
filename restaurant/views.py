"""Представления приложения restaurant.

Все основные страницы реализованы классовыми представлениями (CBV):

    DishListView    — ListView: список блюд, фильтры, сортировка, пагинация;
    DishDetailView  — DetailView: карточка блюда;
    DishCreateView  — CreateView: добавление блюда;
    DishUpdateView  — UpdateView: редактирование блюда;
    DishDeleteView  — DeleteView: удаление блюда с подтверждением;
    OrderCreateView — FormView: оформление заказа;
    OrderDetailView — DetailView: карточка созданного заказа.
"""
from django.contrib import messages
from django.db import transaction
from django.db.models import Count, Q, Sum
from django.shortcuts import redirect, render
from django.urls import reverse_lazy
from django.views.generic import (
    CreateView,
    DeleteView,
    DetailView,
    FormView,
    ListView,
    UpdateView,
)

from .forms import DishFilterForm, DishForm, OrderForm
from .models import Category, DiningTable, Dish, Order, OrderItem


class DishListView(ListView):
    """Список блюд с фильтрацией по GET-параметрам и пагинацией."""

    model = Dish
    template_name = "restaurant/menu.html"
    context_object_name = "dishes"
    paginate_by = 6  # по 6 блюд на страницу (сетка 3 × 2)

    def get_queryset(self):
        """Базовый queryset + фильтры из GET-формы.

        Параметры комбинируются по логическому «И»: каждое заполненное
        поле сужает выборку. Пустые значения игнорируются.
        """
        # select_related избавляет от проблемы N+1 при обращении к dish.category.
        queryset = super().get_queryset().select_related("category")

        # Форма фильтрации: initial берётся из строки запроса.
        self.filter_form = DishFilterForm(self.request.GET or None)
        if not self.filter_form.is_bound or not self.filter_form.is_valid():
            return queryset

        data = self.filter_form.cleaned_data

        # ?q= — поиск сразу по двум текстовым полям через объект Q.
        search_query = data.get("q")
        if search_query:
            queryset = queryset.filter(
                Q(name__icontains=search_query)
                | Q(description__icontains=search_query)
            )

        # ?category= — фильтр по внешнему ключу.
        category = data.get("category")
        if category:
            queryset = queryset.filter(category=category)

        # ?price_from= / ?price_to= — диапазон цен.
        price_from = data.get("price_from")
        if price_from is not None:
            queryset = queryset.filter(price__gte=price_from)
        price_to = data.get("price_to")
        if price_to is not None:
            queryset = queryset.filter(price__lte=price_to)

        # ?is_available=1 / 0 — булев фильтр.
        availability = data.get("is_available")
        if availability == "1":
            queryset = queryset.filter(is_available=True)
        elif availability == "0":
            queryset = queryset.filter(is_available=False)

        # ?ordering= — сортировка результата.
        ordering = data.get("ordering")
        if ordering:
            queryset = queryset.order_by(ordering)

        return queryset

    def get_context_data(self, **kwargs):
        """Дополняем контекст формой фильтра и параметрами для пагинации."""
        context = super().get_context_data(**kwargs)
        filter_form = getattr(self, "filter_form", DishFilterForm(self.request.GET or None))
        context["filter_form"] = filter_form
        context["categories"] = (
            Category.objects.annotate(dishes_count=Count("dishes")).order_by("name")
        )
        context["has_filters"] = filter_form.has_filters() if filter_form else False

        # Все текущие GET-параметры, кроме номера страницы: их нужно
        # сохранить в ссылках пагинации.
        params = self.request.GET.copy()
        params.pop("page", None)
        context["querystring"] = params.urlencode()
        return context


class DishDetailView(DetailView):
    """Карточка блюда с оптимизированными запросами."""

    model = Dish
    template_name = "restaurant/dish_detail.html"
    context_object_name = "dish"

    def get_queryset(self):
        return (
            super()
            .get_queryset()
            .select_related("category")
            .prefetch_related("order_items__order")
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["ordered_times"] = self.object.order_items.aggregate(
            total_qty=Sum("quantity")
        )["total_qty"] or 0
        return context


class DishCreateView(CreateView):
    """Добавление нового блюда в меню."""

    model = Dish
    form_class = DishForm
    template_name = "restaurant/dish_form.html"
    success_url = reverse_lazy("restaurant:dish_list")

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, f"Блюдо «{self.object.name}» добавлено в меню.")
        return response

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["is_update"] = False
        context["page_title"] = "Добавить блюдо"
        return context


class DishUpdateView(UpdateView):
    """Редактирование существующего блюда."""

    model = Dish
    form_class = DishForm
    template_name = "restaurant/dish_form.html"
    success_url = reverse_lazy("restaurant:dish_list")

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, f"Блюдо «{self.object.name}» сохранено.")
        return response

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["is_update"] = True
        context["page_title"] = f"Редактирование: {self.object.name}"
        return context


class DishDeleteView(DeleteView):
    """Удаление блюда с подтверждением через POST-форму."""

    model = Dish
    template_name = "restaurant/dish_confirm_delete.html"
    context_object_name = "dish"
    success_url = reverse_lazy("restaurant:dish_list")

    def form_valid(self, form):
        # Удаление фиксируется в messages до фактического удаления объекта.
        name = self.object.name
        response = super().form_valid(form)
        messages.success(self.request, f"Блюдо «{name}» удалено.")
        return response


class OrderCreateView(FormView):
    """Оформление заказа: столик + блюдо + количество."""

    template_name = "restaurant/order_form.html"
    form_class = OrderForm

    def dispatch(self, request, *args, **kwargs):
        if not DiningTable.objects.filter(status=DiningTable.STATUS_FREE).exists():
            return render(
                request,
                self.template_name,
                {"form": self.get_form(), "has_free_tables": False},
            )
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        table = form.cleaned_data["table"]
        dish = form.cleaned_data["dish"]
        quantity = form.cleaned_data["quantity"]

        with transaction.atomic():
            order = Order.objects.create(table=table, total=dish.price * quantity)
            OrderItem.objects.create(order=order, dish=dish, quantity=quantity)
            table.status = DiningTable.STATUS_BUSY
            table.save(update_fields=["status"])

        messages.success(self.request, f"Заказ №{order.pk} успешно оформлен.")
        return redirect("orders:order_success", pk=order.pk)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["has_free_tables"] = True
        return context


class OrderDetailView(DetailView):
    """Карточка созданного заказа (страница успешного оформления)."""

    model = Order
    template_name = "restaurant/order_success.html"
    context_object_name = "order"

    def get_queryset(self):
        return (
            super()
            .get_queryset()
            .select_related("table")
            .prefetch_related("items__dish")
        )
