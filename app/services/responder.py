"""Модуль для отправки откликов на задачи."""

import asyncio

from app.circuit_breaker import CircuitBreaker

circuit_breaker = CircuitBreaker()


class TaskResponder:
    """Сервис для отправки откликов."""

    @circuit_breaker
    async def send_response(self, _task: dict) -> None:
        """
        Отправляет отклик на конкретную задачу.

        Args:
            task: Задача, на которую нужно откликнуться.
        """
        await asyncio.sleep(0)  # Имитация асинхронной операции
