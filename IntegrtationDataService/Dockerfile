# Используем Python 3.11 (стабильная версия)
FROM python:3.11-slim

# Устанавливаем рабочую директорию
WORKDIR /app

# Устанавливаем системные зависимости для psycopg2
RUN apt-get update && apt-get install -y \
    libpq-dev \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Копируем файл зависимостей
COPY requirements.txt .

# Устанавливаем Python зависимости
RUN pip install --no-cache-dir -r requirements.txt

# Копируем код приложения
COPY . .

# Переменные окружения по умолчанию
ENV API_HOST=0.0.0.0
ENV API_PORT=8000

# Открываем порт
EXPOSE 8000

# Команда запуска
# 1. Применяем миграции
# 2. Запускаем сервер
CMD ["sh", "-c", "alembic upgrade head && uvicorn app.main:app --host $API_HOST --port $API_PORT"]
