
# Quiz Constructor API

Серверное приложение для конструктора и прохождения викторин.

Проект разработан с использованием Python, FastAPI и PostgreSQL.

## Возможности

- Получение списка викторин.
- Получение вопросов и вариантов ответов.
- Проверка ответов пользователя.
- Подсчёт результатов.
- Сохранение результатов прохождения в PostgreSQL.
- Получение сохранённого результата.

## Технологии

- Python 3.12
- FastAPI
- PostgreSQL 18
- SQLAlchemy
- Docker
- Pytest
- GitHub Actions
- OpenAPI / Swagger UI

## Запуск через Docker Compose

1. Склонировать репозиторий.
2. Создать файл `.env` на основе `.env.example`.
3. Выполнить команду:

```bash
docker compose up -d --build
```

Сервер будет доступен по адресу:

http://localhost:8000

Документация API:

http://localhost:8000/docs

Проверка состояния:

http://localhost:8000/api/health

## Запуск тестов

```bash
pip install -r requirements.txt
pytest -v
```

## Docker image

Образ будет опубликован в GitHub Container Registry:

`ghcr.io/Kl1menty/quiz-server:latest`

Для запуска опубликованного образа будет предоставлена инструкция с использованием Docker Compose.

## Документация

[OpenAPI / Swagger UI](https://Kl1menty.github.io/quiz-server/)
