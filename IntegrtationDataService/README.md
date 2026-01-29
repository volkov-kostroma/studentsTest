# Integration Data Service

Микросервис синхронизации справочника учебных групп.

## Быстрый старт

### Запуск через Docker Compose

```bash
# Перейти в корневой каталог проекта (studentsTest)
cd studentsTest

# Запустить сервисы (БД + приложение)
docker-compose up -d --build

# Проверить статус
docker-compose ps

# Посмотреть логи
docker-compose logs -f integration_service
```

Сервисы работают в виртуальной сети `studentNet`.

После запуска:
- API доступен по адресу: http://localhost:8000
- Документация Swagger: http://localhost:8000/docs
- Документация ReDoc: http://localhost:8000/redoc

### Локальный запуск (для разработки)

```bash
# Создать виртуальное окружение
python -m venv venv
source venv/bin/activate  # Linux/Mac
# или
venv\Scripts\activate  # Windows

# Установить зависимости
pip install -r requirements.txt

# Создать файл .env (скопировать из примера)
cp .env.example .env

# Запустить PostgreSQL (например, через Docker)
docker run -d --name groups_db \
  -e POSTGRES_USER=postgres \
  -e POSTGRES_PASSWORD=postgres \
  -e POSTGRES_DB=groups_db \
  -p 5432:5432 \
  postgres:15

# Применить миграции
alembic upgrade head

# Запустить сервер
uvicorn app.main:app --reload
```

## API Endpoints

### Синхронизация

```bash
# Синхронизировать данные за 2025-2026 учебный год
curl -X POST http://localhost:8000/api/v1/sync \
  -H "Content-Type: application/json" \
  -d '{"from_year": 2025, "to_year": 2025}'
```

### Поиск групп

```bash
# Поиск групп с фильтрами
curl "http://localhost:8000/api/v1/groups/search?from_year=2025&to_year=2025&name_fragment=ИС&kurs=1"
```

### Периоды

```bash
# Получить список периодов
curl http://localhost:8000/api/v1/periods

# Получить период по названию
curl http://localhost:8000/api/v1/periods/2025-2026
```

### Группы

```bash
# Получить группы периода
curl http://localhost:8000/api/v1/periods/2025-2026/groups

# Получить конкретную группу
curl http://localhost:8000/api/v1/periods/2025-2026/groups/8448
```

### Health checks

```bash
# Проверка работоспособности
curl http://localhost:8000/health

# Проверка готовности (включая БД)
curl http://localhost:8000/ready
```

## Структура проекта

```
IntegrtationDataService/
├── app/
│   ├── __init__.py
│   ├── main.py              # Точка входа FastAPI
│   ├── config.py            # Конфигурация
│   ├── database.py          # Подключение к БД
│   ├── models/              # SQLAlchemy модели
│   │   ├── academic_period.py
│   │   ├── group.py
│   │   └── sync_run.py
│   ├── schemas/             # Pydantic схемы
│   │   ├── academic_period.py
│   │   ├── group.py
│   │   └── sync.py
│   ├── repositories/        # Слой работы с БД
│   │   ├── period_repository.py
│   │   └── group_repository.py
│   ├── services/            # Бизнес-логика
│   │   ├── sync_service.py
│   │   ├── group_service.py
│   │   ├── period_service.py
│   │   └── external_api_client.py
│   └── routers/             # REST эндпоинты
│       ├── sync.py
│       ├── groups.py
│       ├── periods.py
│       └── health.py
├── migrations/              # Alembic миграции
│   ├── versions/
│   └── env.py
├── tests/                   # Тесты
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── alembic.ini
└── TECH_SPEC.md            # Техническое задание
```

## Переменные окружения

| Переменная | Описание | По умолчанию |
|------------|----------|--------------|
| DATABASE_URL | URL подключения к PostgreSQL | postgresql://postgres:postgres@localhost:5432/groups_db |
| EXTERNAL_API_BASE_URL | URL внешнего API | https://eios.kosgos.ru |
| API_HOST | Хост для запуска сервера | 0.0.0.0 |
| API_PORT | Порт для запуска сервера | 8000 |
| EXTERNAL_API_TIMEOUT | Таймаут запроса к внешнему API (сек) | 30 |
| EXTERNAL_API_RETRIES | Количество повторных попыток | 3 |

## Остановка сервисов

```bash
# Остановить контейнеры
docker-compose down

# Остановить и удалить данные
docker-compose down -v
```
