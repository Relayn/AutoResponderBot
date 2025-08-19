"""Модуль для отправки уведомлений пользователю."""

import asyncio


class Notifier:
    """Сервис для отправки уведомлений."""

    async def send_notification(self, _message: str) -> None:
        """
        Отправляет уведомление в Telegram.

        Args:
            message: Текст сообщения для отправки.
        """
        await asyncio.sleep(0)  # Имитация асинхронной операции
