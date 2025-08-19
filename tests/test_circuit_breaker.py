import asyncio

import pytest

from app.circuit_breaker import CircuitBreaker
from app.exceptions import CircuitBreakerOpenError


@pytest.mark.asyncio
async def test_cb_closes_on_success():
    """Проверяет, что CB остается в закрытом состоянии при успешных вызовах."""
    breaker = CircuitBreaker(failure_threshold=2, recovery_timeout=10)

    @breaker
    async def success_func():
        return "OK"

    assert await success_func() == "OK"
    assert breaker._state.value == "closed"


@pytest.mark.asyncio
async def test_cb_opens_after_threshold_failures():
    """Проверяет, что CB открывается после N последовательных ошибок."""
    breaker = CircuitBreaker(failure_threshold=2, recovery_timeout=10)
    call_count = 0

    @breaker
    async def fail_func():
        nonlocal call_count
        call_count += 1
        raise ValueError("Failed")

    # Первые два вызова должны вызвать ошибку и изменить состояние
    with pytest.raises(ValueError):
        await fail_func()
    with pytest.raises(ValueError):
        await fail_func()

    assert breaker._state.value == "open"
    assert call_count == 2

    # Третий вызов должен быть заблокирован
    with pytest.raises(CircuitBreakerOpenError):
        await fail_func()
    assert call_count == 2  # Убеждаемся, что функция не была вызвана снова


@pytest.mark.asyncio
async def test_cb_half_open_after_timeout():
    """Проверяет, что CB переходит в half-open и позволяет один вызов."""
    breaker = CircuitBreaker(failure_threshold=1, recovery_timeout=0.1)

    @breaker
    async def fail_func():
        raise ValueError("Failed")

    # Открываем выключатель
    with pytest.raises(ValueError):
        await fail_func()
    assert breaker._state.value == "open"

    # Ждем таймаут
    await asyncio.sleep(0.15)

    # Следующий вызов должен быть в состоянии half-open и снова провалиться
    with pytest.raises(ValueError):
        await fail_func()
    assert breaker._state.value == "open"  # Снова открыт


@pytest.mark.asyncio
async def test_cb_closes_after_success_in_half_open():
    """Проверяет, что CB закрывается после успешного вызова в half-open."""
    breaker = CircuitBreaker(failure_threshold=1, recovery_timeout=0.1)
    should_fail = True

    @breaker
    async def flaky_func():
        if should_fail:
            raise ValueError("Failed")
        return "OK"

    # Открываем выключатель
    with pytest.raises(ValueError):
        await flaky_func()
    assert breaker._state.value == "open"

    # Ждем таймаут
    await asyncio.sleep(0.15)

    # Успешный вызов в состоянии half-open
    should_fail = False
    assert await flaky_func() == "OK"
    assert breaker._state.value == "closed"
