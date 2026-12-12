# Django Stripe Payment

![CI](https://github.com/IvanP1astun/Django-Stripe-Payment/actions/workflows/ci.yml/badge.svg)

Тестовое задание: интеграция платёжной системы Stripe (Checkout) в Django-приложение.

## Возможности

- Модель `Item` (название, описание, цена в центах).
- `GET /item/{id}/` — HTML-страница товара с кнопкой «Купить».
- `GET /buy/{id}/` — создаёт Stripe Checkout Session и возвращает её `id`.
- `Order` — несколько товаров в одном платеже: `GET /order/{id}/` и `GET /buy-order/{id}/`.
- `Discount` и `Tax` — скидка и налог на заказ; при сохранении в админке автоматически создаются Coupon и TaxRate в Stripe.
- Страницы `/success/` и `/cancel/` для возврата после оплаты.
- Django Admin для управления всеми моделями.
- Docker / docker-compose, CI на GitHub Actions (flake8, проверка миграций, тесты).

## Настройка

Все секреты берутся из переменных окружения (или файла `.env`). Скопируйте шаблон и заполните его:

```bash
cp .env.example .env
```

| Переменная | Назначение |
|---|---|
| `SECRET_KEY` | секретный ключ Django (обязателен, если `DEBUG` выключен) |
| `DEBUG` | `True` / `False`, по умолчанию `False` |
| `ALLOWED_HOSTS` | хосты через запятую |
| `STRIPE_PUBLIC_KEY` | публичный ключ Stripe (`pk_test_...`) |
| `STRIPE_SECRET_KEY` | секретный ключ Stripe (`sk_test_...`) |
| `STRIPE_CURRENCY` | валюта, по умолчанию `usd` |

Тестовые ключи: https://dashboard.stripe.com/test/apikeys

## Локальный запуск

Требуется Python 3.11+.

```bash
git clone https://github.com/IvanP1astun/Django-Stripe-Payment.git
cd Django-Stripe-Payment

python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

pip install -r requirements.txt
cp .env.example .env            # и заполните ключи

python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Приложение: http://localhost:8000, админка: http://localhost:8000/admin/.
Создайте в админке товар и откройте `/item/<id>/`.

## Docker

```bash
cp .env.example .env
docker compose up --build
```

Миграции применяются при старте контейнера, база SQLite хранится в томе `db_data`.
Суперпользователь:

```bash
docker compose exec web python manage.py createsuperuser
```

## Тесты

```bash
SECRET_KEY=test python manage.py test
```

Обращения к Stripe в тестах замоканы, ключи и сеть не нужны.
