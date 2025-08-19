"""Общие вспомогательные утилиты для приложения."""

import asyncio
import logging
import random

logger = logging.getLogger(__name__)


async def human_like_delay(min_seconds: float, max_seconds: float) -> None:
    """
    Выполняет асинхронную задержку на случайное время в заданном диапазоне.

    Args:
        min_seconds: Минимальная граница задержки.
        max_seconds: Максимальная граница задержки.
    """
    if min_seconds >= max_seconds:
        delay = min_seconds
    else:
        delay = random.uniform(min_seconds, max_seconds)

    logger.info("Имитация человеческого поведения: пауза на %.2f секунд.", delay)
    await asyncio.sleep(delay)
