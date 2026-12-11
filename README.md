# Практикум по интернет-технологиям

Репозиторий содержит игру с журналированием, REST API для управления задачами и автоматические проверки на GitHub Actions.

## Запустить игру

Нужны Python 3.12 и Tkinter. Запуск из корня репозитория:

```bash
LOG_LEVEL=DEBUG python main.py
```

Стрелки влево и вправо двигают блоки, стрелка вверх поворачивает, стрелка вниз ускоряет спуск. Полный ряд приносит 100 очков. Правила поля и обработка столкновений реализованы в `falling_blocks.py`. Окно и клавиатура обслуживаются в `main.py`.

Игра пишет сообщения в консоль и в `tetris.log`. По умолчанию включён `DEBUG`. Можно установить `LOG_LEVEL=WARNING`, чтобы оставить предупреждения и ошибки.

| Событие | Уровень |
| --- | --- |
| Фигура появилась или переместилась | DEBUG |
| Открытие окна, очистка ряда, завершение | INFO |
| Заблокированный ход | WARNING |
| Нажатие E для демонстрации ошибки | ERROR |
| Поле заполнено или Tkinter не смог открыть окно | CRITICAL |

## Запустить TaskFlow

В каталоге API поднимаются PostgreSQL и контейнер FastAPI. Скрипт запуска применяет миграции Alembic после готовности базы.

```bash
cd taskflow-api
cp .env.example .env
docker compose up --build --wait
```

Открой [Swagger UI](http://localhost:8000/docs) или проверь [состояние БД](http://localhost:8000/health). При недоступной БД проверка возвращает HTTP 503. Порт меняется через `API_PORT`, уровень сообщений API — через `LOG_LEVEL`.

| Путь | Ресурс и фильтры |
| --- | --- |
| `/v1/projects` | Проекты |
| `/v1/users` | Пользователи |
| `/v1/labels` | Метки |
| `/v1/tasks` | Задачи. Фильтры `project_id`, `assignee_id`, `label_id`, `status`, `priority` |
| `/v1/comments` | Комментарии. Фильтры `task_id`, `author_id` |

Каждый ресурс поддерживает список, создание и операции с записью по ID. `PATCH` изменяет только переданные поля. За уникальность и ссылочную целостность отвечает PostgreSQL. При нарушении ограничения запрос завершается с HTTP 409.

```bash
curl -fsS -X POST http://localhost:8000/v1/projects \
  -H 'Content-Type: application/json' \
  --data '{"name":"Подготовка к зачёту","description":"Собрать примеры для демонстрации"}'
curl -fsS 'http://localhost:8000/v1/tasks?status=open&priority=high'
docker compose exec api alembic current
docker compose down
```

Данные сохраняются в томе `pgdata` после остановки. Если меняешь реквизиты PostgreSQL в локальной конфигурации, обнови и `DATABASE_URL`. Специальные символы в логине и пароле для URL нужно закодировать.

## Проверить работу

Команды выполняются из корня:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r taskflow-api/requirements-dev.txt
python -m ruff check .
python -m ruff format --check .
python -m mypy main.py falling_blocks.py taskflow-api/app
python -m pytest
```

В CI три задания. `style` проверяет формат и стиль. `analyzer` проверяет типы. `tests` запускает тесты с PostgreSQL и проверяет запуск через Docker Compose. Локально pytest использует временную SQLite, а переменная `TEST_DATABASE_URL` позволяет подключить отдельную тестовую PostgreSQL.
