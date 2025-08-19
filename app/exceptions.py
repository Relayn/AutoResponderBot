"""Модуль с кастомными исключениями приложения."""


class CircuitBreakerOpenError(Exception):
    """Исключение, выбрасываемое, когда Circuit Breaker находится в состоянии 'Open'."""

    def __init__(self, message: str = "Circuit breaker is open"):
        """Инициализирует исключение."""
        self.message = message
        super().__init__(self.message)
