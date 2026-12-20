# Футбольная лига

Учебная практика: база данных PostgreSQL, Python (psycopg2) и сайт на Flask.

## Структура репозитория

- `code/` — весь код проекта (сайт, скрипты, проверки)
- `photos/` — скриншоты работающего сайта

## Запуск

```
cd code
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

1. Скопируй `.env.example` в `.env` и впиши свои пароли (файл `.env` в репозиторий не попадает).
2. Создай базу `football_league` в PostgreSQL.
3. Подготовь данные и права:

```
python -m scripts.create_tables
python -m scripts.load_data
python -m scripts.add_assists
python -m scripts.create_views
python -m scripts.add_stats
python -m scripts.setup_site
```

4. Запусти сайт: `flask --app app run --debug` и открой http://127.0.0.1:5000

Роли сайта: `admin`, `referee`, `viewer`. Права заданы в самой базе через GRANT и REVOKE.
Демо-пользователи создаёт `setup_site`; пароли после установки лучше сменить (`python -m scripts.create_user`).

Проверки: `python -m pytest checks/test_site.py -v`
