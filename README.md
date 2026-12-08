# Ресторан «Уют» — Django-проект (вариант 8)

Учебный проект по практическим занятиям **№5-6** (ER-диаграмма, модели,
разбиение на модули) и **№7-8** (маршрутизация, представления, формы,
классовые представления, шаблонные теги, Bootstrap 5).

## Стек

* Python 3.10+ (проверено на 3.14);
* Django 5.2;
* SQLite;
* Bootstrap 5.3 + Bootstrap Icons (CDN).

## Структура проекта

```
restaurant_variant8_pz7-8/
├── manage.py
├── requirements.txt
├── db.sqlite3                  # база SQLite (создаётся миграциями)
├── templates/
│   └── base.html               # общий каркас: navbar, footer, toast
├── restaurant_project/         # конфигурация проекта
│   ├── settings.py
│   ├── urls.py                 # корневая маршрутизация + include()
│   ├── asgi.py
│   └── wsgi.py
├── core/                       # приложение «ядро»: главная и статистика
│   ├── urls.py
│   ├── views.py
│   └── templates/core/
│       ├── home.html
│       └── stats.html
└── restaurant/                 # приложение «ресторан»
    ├── admin.py
    ├── forms.py
    ├── models.py
    ├── urls.py                 # /menu/...
    ├── order_urls.py           # /orders/...
    ├── views.py                # CBV: ListView, DetailView, CreateView, FormView
    ├── migrations/
    ├── management/commands/seed_demo.py
    ├── templatetags/
    │   ├── __init__.py
    │   └── restaurant_tags.py  # simple tag, inclusion tag, фильтры
    └── templates/restaurant/
        ├── menu.html
        ├── dish_detail.html
        ├── dish_form.html
        ├── order_form.html
        ├── order_success.html
        └── tags/
            ├── popular_dishes.html
            └── category_filter.html
```

## Запуск

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo          # демонстрационные данные (необязательно)
python manage.py createsuperuser    # доступ в /admin/
python manage.py runserver
```

Адреса:

| URL | Назначение |
| --- | --- |
| `/` | главная страница |
| `/stats/` | статистика |
| `/menu/` | меню блюд (поиск, фильтры, сортировка, пагинация) |
| `/menu/new/` | добавление блюда |
| `/menu/<pk>/edit/` | редактирование блюда |
| `/menu/<pk>/delete/` | удаление блюда с подтверждением |
| `/menu/<pk>/` | карточка блюда |
| `/orders/create/` | оформление заказа |
| `/orders/<pk>/` | карточка заказа |
| `/admin/` | админ-панель |

## Что реализовано по заданию ПЗ №7-8

**Часть 1. Маршрутизация, представления, формы**

* `app_name` во всех файлах маршрутов, `include()` в корневом `urls.py`;
* GET-представления: главная, статистика, список блюд, карточка блюда;
* фильтрация `?q=` и `?category=`, `select_related()`, `get_object_or_404()`
  (через `DetailView`);
* POST: добавление блюда и оформление заказа, валидация в формах,
  `transaction.atomic()`, паттерн Post/Redirect/Get;
* обработка ошибок: 404, 400 (невалидная форма), проверка свободных столиков.

**Часть 2. CBV, шаблонные теги, Bootstrap**

* `ListView` (фильтрация + пагинация + `get_context_data`),
  `DetailView` (оптимизация `select_related`/`prefetch_related`),
  `CreateView` (`form_class`, `success_url`, `form_valid`),
  `FormView` (заказ) — все страницы на CBV;
* собственные теги: `total_dishes`, `free_tables`, `average_price`
  (simple tag), `show_popular_dishes`, `show_category_filter`
  (inclusion tag), фильтры `currency`, `weight_label`, `status_color`;
* Bootstrap 5: navbar с иконками, сетка, карточки, таблицы, формы,
  модальные окна быстрого просмотра, toast-уведомления, breadcrumbs,
  адаптивная вёрстка.

## Что реализовано по заданию ПЗ №9-10

**Админ-панель**

* все модели зарегистрированы через `@admin.register`;
* для главной модели `Dish`: `list_display` с `category__name`, `list_filter`
  (булево, FK, дата), `search_fields`, `ordering`, `list_select_related`,
  `list_editable`;
* форма редактирования разделена на `fieldsets`, поле `created_at` доступно
  только для чтения (`readonly_fields`);
* пользовательские действия: «Отметить как доступные», «Снять с меню»,
  «Отметить заказы выполненными» (`@admin.action`).

**Фильтрация (GET)**

* `DishFilterForm` (`forms.Form`) с шестью параметрами: `q`, `category`,
  `price_from`, `price_to`, `is_available`, `ordering`;
* условия комбинируются по «И», пустые значения игнорируются, поиск по двум
  полям выполняется через `Q`;
* параметры фильтра сохраняются в ссылках пагинации через
  `request.GET.copy()`, `pop('page')` и `urlencode()`.

**Формы (POST)**

* `DishForm` (`ModelForm`) с `fields`, `widgets`, `labels`;
* `CreateView`, `UpdateView` и `DeleteView` (удаление только POST-запросом);
* валидация `clean_<field>` и кросс-полевая `clean()`;
* вывод `{{ field.errors }}` и `{{ form.non_field_errors }}`,
  сообщения через `messages` (toast).
