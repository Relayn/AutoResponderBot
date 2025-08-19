"""Реализация паттерна Circuit Breaker в виде асинхронного декоратора."""

import asyncio
import time
from enum import Enum
from functools import wraps
from typing import Any, Callable, Coroutine

from app.exceptions import CircuitBreakerOpenError


class CircuitBreakerState(Enum):
    """Перечисление состояний Circuit Breaker."""

    CLOSED = "closed"
    OPEN = "open"
    HALF_OPEN = "half_open"


class CircuitBreaker:
    """
    Асинхронный декоратор, реализующий паттерн Circuit Breaker.

    Отслеживает последовательные сбои в оборачиваемой функции. После
    достижения порога `failure_threshold` переходит в состояние 'OPEN',
    блокируя дальнейшие вызовы на время `recovery_timeout`.
    """

    def __init__(
        self,
        failure_threshold: int = 3,
        recovery_timeout: int = 60,
    ):
        """
        Инициализирует Circuit Breaker.

        Args:
            failure_threshold: Количество последовательных ошибок для размыкания.
            recovery_timeout: Время в секундах, после которого будет предпринята
                              попытка восстановления (переход в HALF_OPEN).
        """
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self._state = CircuitBreakerState.CLOSED
        self._failure_count = 0
        self._last_failure_time: float = 0.0
        self._lock = asyncio.Lock()

    def __call__(
        self, func: Callable[..., Coroutine[Any, Any, Any]]
    ) -> Callable[..., Coroutine[Any, Any, Any]]:
        """Позволяет использовать класс как декоратор."""

        @wraps(func)
        async def wrapper(*args: Any, **kwargs: Any) -> Any:
            async with self._lock:
                if self._state == CircuitBreakerState.OPEN:
                    if (
                        time.monotonic() - self._last_failure_time
                        > self.recovery_timeout
                    ):
                        self._state = CircuitBreakerState.HALF_OPEN
                    else:
                        raise CircuitBreakerOpenError()

                if self._state == CircuitBreakerState.HALF_OPEN:
                    # Разрешаем один пробный вызов
                    pass

            try:
                result = await func(*args, **kwargs)
            except Exception as e:
                await self._on_failure()
                raise e
            else:
                await self._on_success()
                return result

        return wrapper

    async def _on_success(self) -> None:
        """Обработчик успешного вызова."""
        async with self._lock:
            if self._state == CircuitBreakerState.HALF_OPEN:
                self._state = CircuitBreakerState.CLOSED
                self._failure_count = 0

    async def _on_failure(self) -> None:
        """Обработчик неудачного вызова."""
        async with self._lock:
            self._failure_count += 1
            if self._failure_count >= self.failure_threshold:
                self._state = CircuitBreakerState.OPEN
                self._last_failure_time = time.monotonic()
