"""Модуль для получения (сбора) задач из внешних источников."""

import asyncio

from app.circuit_breaker import CircuitBreaker

circuit_breaker = CircuitBreaker()


class TaskFetcher:
    """Сервис для сбора новых задач."""

    @circuit_breaker
    async def fetch_tasks(self) -> list:
        """
        Получает новые задачи из источника.

        Returns:
            list: Список найденных задач (пока пустой).
        """
        await asyncio.sleep(0)  # Имитация асинхронной операции
        return []
