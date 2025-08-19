"""Главный файл для запуска приложения AutoResponderBot."""

import asyncio
import logging
import sys

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from pydantic import ValidationError

from app.config import Settings
from app.database import create_db_and_tables
from app.services.fetcher import TaskFetcher
from app.services.filter import TaskFilter
from app.services.notifier import Notifier
from app.services.responder import TaskResponder
from app.utils import human_like_delay

# Настройка базового логирования
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(name)s - %(message)s",
    stream=sys.stdout,
)
logger = logging.getLogger(__name__)


async def check_and_respond_to_tasks(settings: Settings) -> None:
    """
    Основная задача, выполняемая планировщиком.

    Оркестрирует вызовы сервисов для выполнения полного цикла работы бота.
    """
    logger.info("Запуск проверки новых задач...")

    # --- Инициализация сервисов ---
    fetcher = TaskFetcher()
    task_filter = TaskFilter()
    responder = TaskResponder()
    notifier = Notifier()

    # --- Основной конвейер (pipeline) ---
    try:
        # 1. Получаем задачи
        tasks = await fetcher.fetch_tasks()
        logger.info("Найдено %d новых задач.", len(tasks))

        # 2. Фильтруем задачи
        filtered_tasks = await task_filter.filter_tasks(tasks)
        logger.info("%d задач прошло фильтрацию.", len(filtered_tasks))

        # 3. Отправляем отклики
        for task in filtered_tasks:
            await human_like_delay(
                settings.bot.behavior.min_delay_seconds,
                settings.bot.behavior.max_delay_seconds,
            )
            await responder.send_response(task)
            await notifier.send_notification(f"Отправлен отклик на задачу: {task}")
            logger.info("Отправлен отклик на задачу: %s", task)

    except Exception as e:
        logger.error("Произошла ошибка в главном цикле: %s", e, exc_info=True)
        await notifier.send_notification(f"Критическая ошибка в работе бота: {e}")

    logger.info("Проверка задач завершена.")


async def main() -> None:
    """Главная асинхронная функция для инициализации и запуска бота."""
    logger.info("Запуск бота...")

    try:
        settings = Settings()
        logger.info("Конфигурация успешно загружена.")
    except ValidationError as e:
        logger.critical("Ошибка валидации конфигурации:\n%s", e)
        raise

    try:
        create_db_and_tables(settings.DATABASE_URL)
        logger.info("База данных успешно инициализирована.")
    except Exception as e:
        logger.critical("Ошибка инициализации базы данных: %s", e)
        raise

    scheduler = AsyncIOScheduler()
    scheduler.add_job(
        check_and_respond_to_tasks,
        "interval",
        seconds=settings.bot.scheduler.interval_seconds,
        args=[settings],  # Передаем настройки в задачу
    )

    scheduler.start()
    logger.info(
        "Планировщик запущен с интервалом %d секунд.",
        settings.bot.scheduler.interval_seconds,
    )

    try:
        while True:
            await asyncio.sleep(3600)
    except (KeyboardInterrupt, SystemExit):
        logger.info("Остановка бота...")
        raise
    finally:
        scheduler.shutdown()
        logger.info("Планировщик остановлен.")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except Exception:
        logger.error("Приложение остановлено из-за критической ошибки.")
        sys.exit(1)
