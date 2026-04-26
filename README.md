# Django Stripe Payment

Тестовое задание: интеграция платежной системы Django + Stripe

## 🚀 Функционал

- ✅ Модель `Item` с полями (name, description, price)
- ✅ API метод `GET /buy/{id}` — возвращает Stripe Session ID
- ✅ API метод `GET /item/{id}` — HTML страница товара с кнопкой Buy
- ✅ Django Admin панель для управления моделями
- ✅ Модель `Order` — объединение нескольких Item в один платеж
- ✅ Модели `Discount` и `Tax` — скидки и налоги на заказ
- ✅ Docker + docker-compose для запуска
- ✅ Environment variables для безопасности


## 📋 Требования

- Python 3.11+
- Docker (опционально)
- Stripe аккаунт (тестовый режим)

## 🔧 Установка и запуск

### Локальный запуск

# 1. Клонировать репозиторий
```bash
git clone https://github.com/ВАШ_ЛОГИН/django-stripe-payment.git
```

# 2. Создайте и активируйте виртуальное окружение
```bash
python -m venv venv # Windows
source venv\Scripts\activate # Windows
python3 -m venv venv # Linux / macOS
source venv/bin/activate # Linux / macOS
```

# 3. установить зависимости
```bash
pip instal requirements.txt
```

# 4.Создание и применение миграций
```bash
python manage.py makemigrations
python manage.py migrate
```

# 5.Создание Суперпользователя
```bash
python manage.py createsuperuser
```

# 11. Запустить сервер
```bash
python manage.py runserver
```
http://localhost:8000

### Запуск Docker

## 1. Сборка и запуск
```
docker-compose up --build
```

# Работа в фоновом режиме
```
docker-compose up -d --build
``` 

# 2. Создание и выполнение миграций внутри контейнера
```
docker-compose exec web python manage.py makemigrations
docker-compose exec web python manage.py migrate
```

### Админка

# Login: admin
# Password: admin

## Регестрация нового админа через терминал
```
docker-compose exec web python manage.py createsuperuser
```