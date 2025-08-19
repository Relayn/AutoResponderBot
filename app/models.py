"""Модуль, определяющий модели данных (таблицы БД) с помощью SQLModel."""

from datetime import datetime, timezone
from typing import Optional

from sqlmodel import Field, SQLModel


class Task(SQLModel, table=True):
    """
    Модель, представляющая задачу (проект), найденную ботом.

    Attributes:
        id: Уникальный идентификатор задачи в нашей БД.
        title: Название задачи.
        category: Категория задачи.
        budget: Бюджет (может быть текстовым, например, "договорной").
        description: Полное описание задачи.
        published_at: Дата и время публикации задачи на источнике.
    """

    id: Optional[int] = Field(default=None, primary_key=True)
    title: str
    category: str
    budget: Optional[str] = None
    description: str
    published_at: datetime


class ResponseLog(SQLModel, table=True):
    """
    Модель для логирования откликов, отправленных ботом.

    Attributes:
        id: Уникальный идентификатор записи лога.
        task_id: Внешний ключ, связывающий лог с конкретной задачей.
        status: Статус отклика ('sent', 'error', 'skipped').
        response_text: Полный текст отправленного отклика.
        created_at: Дата и время создания записи лога.
    """

    id: Optional[int] = Field(default=None, primary_key=True)
    task_id: int = Field(foreign_key="task.id")
    status: str
    response_text: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
