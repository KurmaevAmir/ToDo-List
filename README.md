# ToDo List

Бот для управления задачами с использованием Telegram и Django REST API

## Функциональность

- Авторизация через Telegram;
- Клавиатура с командами: `/tasks`, `/add`, `/help`;
- Добавление задач;
- Отображение списка задач с информацией о дедлайне, категориях и 
статусе выполнения;
- Управление задачами и категориями с помощью панели администрирования.

## Архитектура

- Bot - обработка команд;
- API (Django REST Framework) - хранение задачи и категорий, CRUD для задач;
- Redis - хранение токенов пользователей;
- Celery + Redis - отправка уведомлений о дедлайнах;
- PostgreSQL - основная база данных.

## Установка

1. Клонируем репозиторий:
```bash
git clone
cd to_do_list
```

2. Создаём и активируем виртуальное окружение:
```bash
python -m venv venv
source venv/bin/activate
```

3. Настраиваем .env
```dotenv
# Корневой .env:

# Заменяете на Ваш секретный ключ
SECRET_KEY=<SECRET_KEY>

# Вводите параметры базы данных
POSTGRES_DB=<todo_list>
POSTGRES_USER=<postgres>
POSTGRES_PASSWORD=<your_password>
DB_HOST=db
DB_PORT=5432

CELERY_BROKER_URL=redis://redis:6379/0
CELERY_RESULT_BACKEND=redis://redis:6379/0

NOTIFY_SERVICE_URL=http://bot:8080/internal/notify/
```
```dotenv
# .env Telegram бота.

# Указываем токен бота, который можно получить у @BotFather
BOT_TOKEN=<your_bot_token>

# Указываем ваш ID, его можно получить у @userinfobot
ADMIN_ID=<your_tg_id>
HOST=0.0.0.0
PORT=8080
BASE_URL=https://subcritical-nonvernacular-ethelyn.ngrok-free.dev
API_URL=http://web:8000/
REDIS_HOST=redis
REDIS_PORT=6379
```

4. Запускаем контейнеры
```bash
docker compose up --build
```