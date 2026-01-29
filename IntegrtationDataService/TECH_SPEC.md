# Техническое задание (ТЗ)
## CRUD‑микросервис синхронизации справочника учебных групп

## 1. Цель
Разработать микросервис, который:
- по запросу выгружает список групп из внешнего API `https://eios.kosgos.ru/api/raspGrouplist?year=YYYY-YYYY`,
- сохраняет данные в реляционную БД Postgres,
- обеспечивает поиск по `name` (фрагмент), фильтрацию по `kurs`, `facul` при **обязательном** параметре периода «год с‑по»,
- хранит в БД **только один актуальный экземпляр** данных **за каждый академический период**; при повторной синхронизации данные за период полностью заменяются.

## 2. Внешний источник данных
### 2.1. Endpoint
`GET https://eios.kosgos.ru/api/raspGrouplist?year=2025-2026`

### 2.2. Формат ответа (пример)
Ответ содержит JSON с полем `data`, где каждый элемент описывает группу:
- `name`: строка (например, `"20-ИОбз-4"`)
- `id`: число (внешний идентификатор группы)
- `kurs`: число (курс)
- `facul`: строка (факультет/институт)
- `yearName`: строка (академический период, например `"2025-2026"`)
- `facultyID`: число

## 3. Термины и допущения
- **Академический период**: строка `yearName` вида `YYYY-YYYY` (пример: `2025-2026`).
- Параметры синхронизации: `fromYear` и `toYear` — **стартовые годы** (целые числа). Сервис синхронизирует периоды:
  - `fromYear-(fromYear+1)`, `fromYear+1-(fromYear+2)`, …, `toYear-(toYear+1)`.
- Внешний идентификатор группы: поле `id` из API (в сервисе/БД — `external_id`).

## 4. Функциональные требования
### 4.1. Синхронизация
- Вход: `fromYear`, `toYear`.
- Для каждого периода из диапазона:
  - выполнить запрос к внешнему API,
  - сохранить результат в Postgres,
  - обеспечить идемпотентность: **повторный запуск** для того же периода приводит к **замене** набора данных на новый.
- Синхронизация по одному периоду должна быть атомарной (в одной транзакции): либо полностью обновили период, либо не изменили.
- Данные, отсутствующие в новом ответе для периода, должны быть удалены из БД.

### 4.2. Хранение
- В БД должны храниться группы с полями: внешний `id` (как `external_id`), `name`, `kurs`, `facul`, `facultyID` (как `faculty_id`), `yearName` (как `year_name`) + техполя (время вставки/обновления).
- На уровне БД обеспечить уникальность группы в периоде: `(period_id, external_id)`.

### 4.3. Поиск/чтение
- Операция поиска должна принимать обязательные параметры `fromYear`, `toYear`.
- Необязательные параметры фильтрации:
  - `nameFragment` (поиск подстроки без учета регистра),
  - `kurs` (точное совпадение),
  - `facul` (точное совпадение).
- Поддержать пагинацию (`limit`, `offset`) и сортировку (по умолчанию `name ASC`).

### 4.4. CRUD
CRUD трактуется как администрирование данных, находящихся в БД.
- **Periods**: создание/просмотр/удаление периода (обычно создаётся автоматически при sync; ручное создание допустимо).
- **Groups**: просмотр/создание/изменение/удаление группы в рамках периода.
- Важное правило: после повторной синхронизации периода, любые ручные изменения групп за этот период будут перезаписаны (соответствует бизнес‑требованию «данные заменяются на новые»).

## 5. Схема БД (Postgres)
### 5.1. Таблица периодов
`academic_periods`
- `id` BIGSERIAL PK
- `start_year` INT NOT NULL
- `end_year` INT NOT NULL (ожидаемо `end_year = start_year + 1`, проверка может быть бизнес‑валидатором/ограничением)
- `year_name` TEXT NOT NULL (формат `YYYY-YYYY`)
- `created_at` TIMESTAMPTZ NOT NULL DEFAULT now()
- `updated_at` TIMESTAMPTZ NOT NULL DEFAULT now()

Ограничения/индексы:
- UNIQUE (`year_name`)
- INDEX (`start_year`)

### 5.2. Таблица групп
`groups`
- `id` BIGSERIAL PK
- `period_id` BIGINT NOT NULL REFERENCES `academic_periods`(`id`) ON DELETE CASCADE
- `external_id` BIGINT NOT NULL (поле `id` из API)
- `name` TEXT NOT NULL
- `kurs` INT NULL
- `facul` TEXT NULL
- `faculty_id` INT NULL
- `created_at` TIMESTAMPTZ NOT NULL DEFAULT now()
- `updated_at` TIMESTAMPTZ NOT NULL DEFAULT now()

Ограничения/индексы:
- UNIQUE (`period_id`, `external_id`)
- INDEX (`period_id`)
- INDEX (`kurs`)
- INDEX (`facul`)
- Для поиска по фрагменту имени:
  - включить расширение `pg_trgm` и создать GIN индекс на `lower(name)`.

### 5.3. (Опционально, но рекомендуется) Журнал синхронизаций
`sync_runs`
- `id` BIGSERIAL PK
- `period_id` BIGINT NOT NULL REFERENCES `academic_periods`(`id`) ON DELETE CASCADE
- `started_at` TIMESTAMPTZ NOT NULL
- `finished_at` TIMESTAMPTZ NULL
- `status` TEXT NOT NULL CHECK (status IN ('running','success','failed'))
- `items_received` INT NULL
- `error_message` TEXT NULL

## 6. Алгоритм замены данных при sync (на период)
В рамках одной транзакции:
- Upsert периода в `academic_periods` по `year_name`.
- Загрузить новые элементы во временную таблицу (TEMP) или в CTE.
- Выполнить upsert в `groups` по ключу (`period_id`, `external_id`) с обновлением полей.
- Удалить «устаревшие» строки в `groups` для периода, которых нет в новом наборе (`external_id NOT IN (...)`).

Требования к конкурентности:
- Для одного `year_name` синхронизации должны сериализоваться (например, advisory lock по `year_name`).

## 7. Контракт сервиса (REST + OpenAPI)
Базовый префикс: `/api/v1`

### 7.1. Синхронизация
`POST /sync`
- Body:
  - `fromYear` (int, required)
  - `toYear` (int, required)
- Ответ 200:
  - массив результатов по каждому `yearName`: `yearName`, `status`, `itemsReceived`, `startedAt`, `finishedAt`, `error`.
- Ошибки:
  - 400 (невалидный диапазон)
  - 502 (ошибка внешнего API)
  - 500 (внутренняя ошибка)

### 7.2. Поиск групп
`GET /groups/search`
- Query (required): `fromYear`, `toYear`
- Query (optional): `nameFragment`, `kurs`, `facul`, `limit` (default 50, max 500), `offset` (default 0), `sort` (default `name`), `order` (default `asc`).
- Ответ 200:
  - `items`: список групп
  - `page`: `limit`, `offset`, `total`.

### 7.3. CRUD Periods
- `GET /periods?fromYear&toYear` (оба optional) — список периодов.
- `GET /periods/{yearName}` — период по имени.
- `POST /periods` — создать период вручную (если требуется).
- `DELETE /periods/{yearName}` — удалить период и каскадно группы.

### 7.4. CRUD Groups (всегда в контексте периода)
- `GET /periods/{yearName}/groups` — список групп периода (фильтры `kurs/facul/nameFragment` + paging).
- `GET /periods/{yearName}/groups/{externalId}` — одна группа.
- `POST /periods/{yearName}/groups` — создать группу.
- `PUT /periods/{yearName}/groups/{externalId}` — обновить.
- `DELETE /periods/{yearName}/groups/{externalId}` — удалить.

### 7.5. Модели (JSON)
`Group`:
- `yearName`: string
- `externalId`: number
- `name`: string
- `kurs`: number|null
- `facul`: string|null
- `facultyId`: number|null

`SyncRequest`:
- `fromYear`: number
- `toYear`: number

`SyncResultItem`:
- `yearName`: string
- `status`: 'success'|'failed'
- `itemsReceived`: number
- `startedAt`: string (date-time)
- `finishedAt`: string (date-time)
- `error`: string|null

## 8. Нефункциональные требования
- **Docker**: сервис должен поставляться с `Dockerfile` и примером `docker-compose` (с Postgres).
- **Миграции**: schema migrations (Flyway/Liquibase/Alembic/Goose — по выбранному стеку).
- **Конфигурация**: ENV переменные: `DATABASE_URL`, `EXTERNAL_API_BASE_URL` (default `https://eios.kosgos.ru`), timeouts/retries.
- **Надёжность**: таймауты на внешний запрос; ретраи (например 3 попытки с backoff) для 5xx/сетевых ошибок.
- **Логи**: структурированные логи; корреляционный `requestId`.
- **Healthchecks**: `GET /health` (liveness), `GET /ready` (проверка БД).
- **Метрики**: `GET /metrics` (Prometheus) — количество sync, длительность, ошибки внешнего API.

## 9. Критерии приёмки
- Синхронизация для `fromYear=2025,toYear=2025` сохраняет данные периода `2025-2026`.
- Повторная синхронизация того же периода не создаёт дублей и заменяет данные (в т.ч. удаляет отсутствующие в новом ответе).
- Поиск `GET /groups/search?fromYear=2025&toYear=2025&nameFragment=ЭБ` возвращает группы, где `name` содержит `ЭБ` (без учета регистра), только из периода `2025-2026`.
- Фильтры `kurs` и `facul` работают совместно.
- Уникальность (`period_id`,`external_id`) гарантирована БД.

## 10. Тестирование
- Юнит‑тесты: парсинг ответа внешнего API, построение `yearName`, валидация входных параметров.
- Интеграционные: sync с мокнутым внешним API + реальный Postgres (testcontainers).
- Нагрузочные/профилирование (минимум): поиск по `nameFragment` на 100k записей с `pg_trgm` индексом.

