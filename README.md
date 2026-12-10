# Интернет-технологии

В корне репозитория находится игра на Python с журналом событий. В каталоге `taskflow-api` — REST API с PostgreSQL. GitHub Actions проверяет оба проекта.

## 1. Тетрис

Установи Python 3.12 с Tkinter и запусти игру из корня репозитория.

```bash
python main.py
```

Стрелки **←** и **→** двигают фигуру, **↑** поворачивает её, **↓** опускает. За каждую заполненную линию начисляется 100 очков. Игра завершается, когда для новой фигуры нет места.

## 2. Журнал логов

Игра пишет сообщения в консоль и в `tetris.log` в рабочем каталоге. Уровень по умолчанию — `DEBUG`. Переменная `LOG_LEVEL` задаёт минимальный уровень.

| Уровень | Пример события |
| --- | --- |
| `DEBUG` | Новая фигура, успешный поворот или фиксация |
| `INFO` | Запуск, очистка линии со счётом или закрытие окна |
| `WARNING` | Движение или поворот заблокированы |
| `ERROR` | Демонстрационное сообщение по клавише **E** в английской раскладке |
| `CRITICAL` | Переполнение поля или ошибка запуска Tkinter |

**PowerShell**

```powershell
$env:LOG_LEVEL = "WARNING"
python main.py
Remove-Item Env:LOG_LEVEL
```

**Bash и zsh**

```bash
LOG_LEVEL=WARNING python main.py
```

При `WARNING` в новых записях будут только `WARNING`, `ERROR` и `CRITICAL`. Если в названии уровня опечатка, игра запишет предупреждение и продолжит с `DEBUG`. Файл дописывается при каждом запуске.

## 3. TaskFlow API

API использует FastAPI, Pydantic, синхронный SQLAlchemy 2, PostgreSQL 16 и миграции Alembic. Для запуска нужен Docker с Compose.

```bash
cd taskflow-api
docker compose up --build -d --wait
```

- [Swagger UI](http://localhost:8000/docs) описывает операции и позволяет их вызвать.
- [GET /health](http://localhost:8000/health) выполняет запрос к БД. При успешном подключении он возвращает `200` и `{"status":"ok","database":"up"}`, при недоступности БД — `503`.
- `docker compose exec api alembic current` показывает применённую ревизию.

Compose ждёт готовности PostgreSQL, применяет миграции и запускает API. Остановка через `docker compose down` сохраняет данные в томе `pgdata`.

| Ресурс | Путь | Фильтры списка |
| --- | --- | --- |
| Пользователи | `/v1/users` | |
| Проекты | `/v1/projects` | |
| Метки | `/v1/labels` | |
| Задачи | `/v1/tasks` | `project_id`, `status`, `priority`, `assignee_id`, `label_id` |
| Комментарии | `/v1/comments` | `task_id`, `author_id` |

У каждого ресурса есть список, получение одной записи, создание, частичное обновление и удаление. `POST` возвращает `201`, `DELETE` — `204` без тела. Отсутствующая запись даёт `404`, конфликт уникальности или связи — `409`, ошибка валидации тела — `422`. `PATCH` меняет только переданные поля. В схеме Swagger значение `null` разрешено для полей, которые можно очистить, например для `description` проекта или `assignee_id` задачи.

При необходимости скопируй `.env.example` в `.env` в каталоге `taskflow-api`. В нём можно настроить `LOG_LEVEL`, параметры PostgreSQL и `DATABASE_URL`. Переменная `API_PORT` меняет внешний порт API. При смене реквизитов PostgreSQL обнови и `DATABASE_URL`.

## 4. Проверки на своём ПК

Команды выполняются из корня репозитория. Тесты игры не требуют открытого окна. Тесты API по умолчанию используют временную SQLite. PostgreSQL можно проверить через Docker по шагам выше или задать `TEST_DATABASE_URL` для отдельной тестовой базы.

**Windows PowerShell**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r taskflow-api/requirements-dev.txt
.\.venv\Scripts\python.exe -m ruff check .
.\.venv\Scripts\python.exe -m ruff format --check .
.\.venv\Scripts\python.exe -m mypy main.py taskflow-api/app
.\.venv\Scripts\python.exe -m unittest discover -s tests
Set-Location taskflow-api
..\.venv\Scripts\python.exe -m pytest
Set-Location ..
```

**Linux и macOS**

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r taskflow-api/requirements-dev.txt
.venv/bin/python -m ruff check .
.venv/bin/python -m ruff format --check .
.venv/bin/python -m mypy main.py taskflow-api/app
.venv/bin/python -m unittest discover -s tests
cd taskflow-api
../.venv/bin/python -m pytest
cd ..
```

## 5. CI в GitHub Actions

Файл `.github/workflows/ci.yml` запускает три задания на push и pull request.

| Задание | Что проверяет |
| --- | --- |
| `style` | Стиль и форматирование Python-кода через Ruff |
| `analyzer` | Типы игры и API через mypy |
| `tests` | Unit-тесты игры и логов через unittest, тесты API на PostgreSQL 16 через pytest |

Unit-тесты игры проверяют перемещение, столкновение со стеной, блокировку поворота, очистку линии и завершение игры. Отдельная проверка сравнивает лог-файл и вывод в консоль при разных значениях `LOG_LEVEL`, включая опечатку. Тест `/health` проверяет ответы при сбое и после восстановления подключения к БД.
