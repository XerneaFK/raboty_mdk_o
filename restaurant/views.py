
from django.contrib import messages
from django.db import transaction
from django.db.models import Count, Sum
from django.shortcuts import redirect, render
from django.urls import reverse_lazy
from django.views.generic import CreateView, DetailView, FormView, ListView

from .forms import DishForm, OrderForm
from .models import Category, DiningTable, Dish, Order, OrderItem


class DishListView(ListView):
    """Список блюд с поиском по названию и фильтром по категории."""

    model = Dish
    template_name = "restaurant/menu.html"
    context_object_name = "dishes"
    paginate_by = 6  # по 6 блюд на страницу (сетка 3 × 2)

    def get_queryset(self):
        """Базовый queryset + фильтрация по GET-параметрам."""
        # select_related избавляет от проблемы N+1 при обращении к dish.category.
        queryset = super().get_queryset().select_related("category")

        search_query = self.request.GET.get("q", "").strip()
        category_id = self.request.GET.get("category", "")

        if search_query:
            queryset = queryset.filter(name__icontains=search_query)
        # .isdigit() защищает от передачи в фильтр мусора вместо идентификатора.
        if category_id.isdigit():
            queryset = queryset.filter(category_id=int(category_id))

        return queryset

    def get_context_data(self, **kwargs):
        """Дополняем контекст категориями и текущими параметрами поиска."""
        context = super().get_context_data(**kwargs)
        context["categories"] = (
            Category.objects.annotate(dishes_count=Count("dishes")).order_by("name")
        )
        context["search_query"] = self.request.GET.get("q", "").strip()
        context["selected_category"] = self.request.GET.get("category", "")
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
        # Сколько раз блюдо заказывали и на какую сумму.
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
        """Сохраняем блюдо и показываем уведомление об успехе."""
        response = super().form_valid(form)
        messages.success(
            self.request,
            f"Блюдо «{self.object.name}» добавлено в меню.",
        )
        return response

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["categories_count"] = Category.objects.count()
        return context


class OrderCreateView(FormView):
    """Оформление заказа: столик + блюдо + количество."""

    template_name = "restaurant/order_form.html"
    form_class = OrderForm

    def dispatch(self, request, *args, **kwargs):
        """Если свободных столиков нет — сразу показываем предупреждение."""
        if not DiningTable.objects.filter(status=DiningTable.STATUS_FREE).exists():
            return render(
                request,
                self.template_name,
                {"form": self.get_form(), "has_free_tables": False},
            )
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        """Создаём заказ и его позицию в одной транзакции."""
        table = form.cleaned_data["table"]
        dish = form.cleaned_data["dish"]
        quantity = form.cleaned_data["quantity"]

        with transaction.atomic():
            order = Order.objects.create(
                table=table,
                total=dish.price * quantity,
            )
            OrderItem.objects.create(order=order, dish=dish, quantity=quantity)
            # Столик становится занятым.
            table.status = DiningTable.STATUS_BUSY
            table.save(update_fields=["status"])

        messages.success(self.request, f"Заказ №{order.pk} успешно оформлен.")
        # Post/Redirect/Get: после POST всегда редирект, а не render.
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
