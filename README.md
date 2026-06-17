# Case 3: AI for Coding — User Management

Учебный проект с модульной архитектурой: модели данных, сервисный слой, HTTP-роуты и утилиты разделены по отдельным пакетам. Демонстрирует работу с SQLite, многопоточностью, OpenAPI-документацией и деплоем в Docker.

## Требования

- Python 3.10+ (локальный запуск)
- Docker и Docker Compose (опционально, для контейнерного запуска)
- Зависимости из `requirements.txt` (единственная внешняя библиотека — Flask)

## Установка

```bash
cd Case_3_AI-for-coding
python -m venv .venv

# Windows
.venv\Scripts\activate

# Linux / macOS
source .venv/bin/activate

pip install -r requirements.txt
```

## Структура проекта

```
Case_3_AI-for-coding/
├── config.py             # Константы (пути, лимиты; поддержка env)
├── database.py           # Подключение к SQLite, init_db()
├── models/               # Модели данных и доступ к БД
│   ├── __init__.py
│   └── user.py           # User (dataclass), UserRepository
├── services/             # Бизнес-логика
│   ├── __init__.py
│   ├── user_service.py
│   ├── auth.py
│   ├── active_users.py
│   └── tasks.py
├── routes/               # HTTP-эндпоинты (Flask Blueprints)
│   ├── __init__.py
│   ├── home.py           # GET /
│   ├── docs.py           # GET /docs, GET /openapi.yaml
│   ├── users.py          # /users
│   └── system.py         # /slow, /wrong
├── app.py                # Фабрика Flask-приложения create_app()
├── main.py               # Точка входа сервера
├── api.py                # Обратная совместимость (делегирует в main)
├── utils.py              # Фасад + self_test()
├── openapi.yaml          # Спецификация OpenAPI 3.1
├── check_endpoints.py    # Smoke-test всех эндпоинтов
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .gitignore
├── users.db              # SQLite (создаётся при запуске, в .gitignore)
└── passwords.txt         # Хеши паролей (в .gitignore)
```

### Слои и ответственность

| Слой | Модули | Задача |
|------|--------|--------|
| **Config** | `config.py` | Константы; `DB_PATH` и `PASSWORDS_PATH` из env |
| **Database** | `database.py` | Соединение с БД, миграция схемы |
| **Models** | `models/user.py` | Структуры данных (`User`) и SQL-репозиторий |
| **Services** | `services/*` | Бизнес-правила (тег `"new"`, хеширование, потоки) |
| **Routes** | `routes/*` | HTTP: валидация запросов, коды ответов, HTML/JSON |
| **App** | `app.py`, `main.py` | Сборка приложения и запуск |
| **Utils** | `utils.py` | Фасад для старых импортов + встроенные тесты |

### Поток зависимостей

```
routes  →  services  →  models  →  database  →  config
app     →  routes
main    →  app, database
utils   →  services, database, config  (фасад)
```

## Запуск

### Локально (Python)

```bash
python main.py
# или
python api.py
```

Сервер слушает `http://0.0.0.0:8080`.

### Docker

```bash
docker compose up --build -d
```

Данные SQLite сохраняются в volume `app-data` (`/data` внутри контейнера).

Остановка:

```bash
docker compose down
```

### Самопроверка модуля

```bash
python utils.py
```

Выполняет `self_test()` и демонстрацию многопоточности.

### Проверка всех эндпоинтов

Сервер должен быть запущен:

```bash
python check_endpoints.py
python check_endpoints.py --base-url http://localhost:8080
```

## Веб-интерфейс и документация

| URL | Описание |
|-----|----------|
| http://localhost:8080/ | Стартовая страница проекта |
| http://localhost:8080/docs | Swagger UI (интерактивная документация) |
| http://localhost:8080/openapi.yaml | Спецификация OpenAPI 3.1 |

## REST API

Базовый URL: `http://localhost:8080`

Полная спецификация — в `openapi.yaml` и на `/docs`.

### `POST /users` — создать пользователя

```json
{
  "name": "alice",
  "tags": ["starter"]
}
```

| Код | Условие |
|-----|---------|
| `201` | Пользователь создан |
| `400` | Пустое имя или неверный тип `tags` |
| `409` | Имя уже занято |

```bash
curl -X POST http://localhost:8080/users \
  -H "Content-Type: application/json" \
  -d "{\"name\": \"alice\", \"tags\": [\"starter\"]}"
```

### `GET /users/<uid>` — получить пользователя по ID

| Код | Условие |
|-----|---------|
| `200` | Найден |
| `404` | Не существует |

### `POST /users/<uid>/activate` — пометить пользователя активным

| Код | Тело |
|-----|------|
| `202` | `{"status": "processing", "active": [...]}` |

### `GET /slow` — демо фоновой нагрузки

| Код | Тело |
|-----|------|
| `202` | `{"status": "processing"}` |

### `GET /wrong` — демо обработки ошибок

| Код | Тело |
|-----|------|
| `500` | `{"error": "division by zero"}` |

## Переменные окружения

| Переменная | По умолчанию | Описание |
|------------|--------------|----------|
| `DB_PATH` | `users.db` | Путь к SQLite |
| `PASSWORDS_PATH` | `passwords.txt` | Файл хешей паролей |

В Docker (`docker-compose.yml`) используются `/data/users.db` и `/data/passwords.txt`.

## Публикация на Docker Hub

```bash
docker build -t your-username/case3-api:latest .
docker login
docker push your-username/case3-api:latest
```

На сервере:

```bash
docker pull your-username/case3-api:latest
docker run -d -p 8080:8080 -v case3-data:/data --restart unless-stopped your-username/case3-api:latest
```

## Справочник модулей

### `config.py`

| Константа | Значение по умолчанию | Описание |
|-----------|----------------------|----------|
| `DB_PATH` | `users.db` | Путь к SQLite |
| `PASSWORDS_PATH` | `passwords.txt` | Файл хешей паролей |
| `MAX_ACTIVE_USERS` | `5` | Лимит активных пользователей |

### `models/user.py`

| Класс / метод | Описание |
|---------------|----------|
| `User` | Dataclass: `id`, `name`, `tags`; метод `to_dict()` |
| `UserRepository.create(name, tags)` | INSERT, возвращает `id` |
| `UserRepository.get_by_id(id)` | SELECT по ID |
| `UserRepository.get_by_name(name)` | SELECT по имени |

### `services/`

| Модуль | Функции |
|--------|---------|
| `user_service` | `add_user`, `get_user_by_id`, `get_user_by_name` |
| `auth` | `store_password`, `is_admin` |
| `active_users` | `set_active`, `get_active_users_snapshot` |
| `tasks` | `long_running_task`, `run_long_running_task_in_thread` |

### Схема БД

```sql
CREATE TABLE users (
    id   INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    tags TEXT NOT NULL   -- JSON-массив строк
);
```

## Архитектура

```
┌─────────────┐     HTTP      ┌─────────────┐
│   Клиент    │ ────────────► │   routes/   │
└─────────────┘  JSON/HTML    └──────┬──────┘
                                     │
                                     ▼
                              ┌─────────────┐
                              │  services/  │
                              └──────┬──────┘
                                     │
                                     ▼
                              ┌─────────────┐
                              │   models/   │
                              └──────┬──────┘
                                     │
                    ┌────────────────┼────────────────┐
                    ▼                ▼                ▼
              users.db       passwords.txt     _active_users
              (SQLite)       (SHA-256)         (in-memory)
```

## Импорты в новом коде

```python
from services.user_service import add_user, get_user_by_id
from models.user import User
from database import init_db

# Обратная совместимость (фасад):
from utils import add_user, init_db, set_active
```

## Безопасность

Проект учебный. Ограничения:

- SHA-256 без соли — для production нужны bcrypt/argon2.
- Нет аутентификации на уровне API.
- Локальное хранение `users.db` и `passwords.txt` (файлы в `.gitignore`).
- Сервер без HTTPS.
