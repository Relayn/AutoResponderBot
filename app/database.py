"""Модуль для управления базой данных."""

from sqlmodel import SQLModel, create_engine

# Импортируем все модели, чтобы SQLModel знал о них при создании таблиц.
# noinspection PyUnresolvedReferences


def create_db_and_tables(database_url: str) -> None:
    """
    Инициализирует соединение с БД и создает таблицы, если их нет.

    Args:
        database_url: Строка подключения к базе данных.
    """
    # connect_args необходим для работы с SQLite в многопоточном окружении,
    # например, с apscheduler.
    engine = create_engine(database_url, connect_args={"check_same_thread": False})
    SQLModel.metadata.create_all(engine)
