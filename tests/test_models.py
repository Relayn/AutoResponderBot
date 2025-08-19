"""Тесты для моделей данных SQLModel."""

from datetime import datetime, timedelta, timezone

from app.models import ResponseLog, Task


def test_task_model_creation():
    """Проверяет успешное создание экземпляра модели Task."""
    now = datetime.now(timezone.utc)
    task = Task(
        title="Test Task",
        category="Development",
        budget="100 USD",
        description="A simple test task.",
        published_at=now,
    )
    assert task.title == "Test Task"
    assert task.category == "Development"
    assert task.budget == "100 USD"
    assert task.description == "A simple test task."
    assert task.published_at == now
    assert task.id is None


def test_response_log_model_creation():
    """Проверяет успешное создание экземпляра модели ResponseLog."""
    log = ResponseLog(
        task_id=1,
        status="sent",
        response_text="Hello, I am interested.",
    )
    assert log.task_id == 1
    assert log.status == "sent"
    assert log.response_text == "Hello, I am interested."
    assert log.id is None


def test_response_log_default_created_at():
    """
    Проверяет, что поле created_at в ResponseLog
    устанавливается автоматически при создании.
    """
    log = ResponseLog(task_id=1, status="sent", response_text="Test response")
    now = datetime.now(timezone.utc)

    # Проверяем, что временная метка была создана
    assert isinstance(log.created_at, datetime)
    # Проверяем, что она в UTC
    assert log.created_at.tzinfo is timezone.utc
    # Проверяем, что она близка к текущему времени (например, в пределах 1 сек)
    assert now - log.created_at < timedelta(seconds=1)
