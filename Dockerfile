# Этап 1: Сборка зависимостей
FROM python:3.11-slim-bullseye AS builder

# Устанавливаем переменные окружения для poetry
ENV POETRY_NO_INTERACTION=1 \
    POETRY_VIRTUALENVS_IN_PROJECT=1 \
    POETRY_CACHE_DIR=/tmp/poetry_cache

WORKDIR /app

# Устанавливаем poetry
RUN pip install poetry

# Копируем файлы для установки зависимостей
COPY pyproject.toml poetry.lock ./

# Устанавливаем зависимости в локальное .venv
RUN poetry install --no-root --without dev

# Этап 2: Создание финального, легковесного образа
FROM python:3.11-slim-bullseye AS final

# Устанавливаем переменные окружения для Python
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

WORKDIR /app

# Создаем непривилегированного пользователя для запуска приложения
RUN addgroup --system appgroup && adduser --system --ingroup appgroup appuser
USER appuser

# Копируем виртуальное окружение со всеми зависимостями из этапа сборки
COPY --from=builder /app/.venv ./.venv
# Копируем исходный код нашего приложения
COPY ./app ./app

# Указываем Python из нашего виртуального окружения как основной
ENV PATH="/app/.venv/bin:$PATH"

# Команда по умолчанию для запуска контейнера (пока просто держим его запущенным)
CMD ["tail", "-f", "/dev/null"]
