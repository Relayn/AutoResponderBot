"""Тесты для вспомогательных утилит."""

import pytest

from app.utils import human_like_delay


@pytest.mark.asyncio
async def test_human_like_delay(mocker):
    """
    Проверяет, что human_like_delay вызывает asyncio.sleep
    со случайным значением в правильном диапазоне.
    """
    mock_sleep = mocker.patch("app.utils.asyncio.sleep")
    mock_uniform = mocker.patch("app.utils.random.uniform", return_value=7.77)

    await human_like_delay(min_seconds=5.0, max_seconds=10.0)

    mock_uniform.assert_called_once_with(5.0, 10.0)
    mock_sleep.assert_awaited_once_with(7.77)
