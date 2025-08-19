"""Тесты для главного модуля приложения app.main."""

from unittest.mock import MagicMock

import pytest

from app import main


@pytest.mark.asyncio
async def test_main_initialization_and_shutdown(mocker):
    """
    Проверяет полный цикл инициализации и штатного завершения работы main().

    Тест мокирует внешние зависимости (конфигурацию, планировщик) и
    проверяет, что:
    1. Конфигурация загружается.
    2. База данных инициализируется.
    3. Планировщик создается и запускается.
    4. При прерывании (KeyboardInterrupt) планировщик корректно останавливается.
    """
    # --- 1. Подготовка (Arrange) ---
    # Мокируем Settings, чтобы не зависеть от реальных файлов
    mock_settings = MagicMock()
    mock_settings.bot.scheduler.interval_seconds = 123
    mock_settings.DATABASE_URL = "sqlite:///test.db"
    mocker.patch("app.main.Settings", return_value=mock_settings)

    # Мокируем функцию инициализации БД
    mock_create_db = mocker.patch("app.main.create_db_and_tables")

    # Мокируем AsyncIOScheduler
    mock_scheduler_class = mocker.patch("app.main.AsyncIOScheduler")
    mock_scheduler_instance = mock_scheduler_class.return_value

    # Мокируем asyncio.sleep, чтобы прервать бесконечный цикл
    mocker.patch("app.main.asyncio.sleep", side_effect=KeyboardInterrupt)

    # --- 2. Действие (Act) ---
    with pytest.raises(KeyboardInterrupt):
        await main.main()

    # --- 3. Проверка (Assert) ---
    # Убеждаемся, что зависимости были вызваны
    main.Settings.assert_called_once()
    mock_create_db.assert_called_once_with("sqlite:///test.db")

    # Проверяем настройку планировщика
    mock_scheduler_class.assert_called_once()
    mock_scheduler_instance.add_job.assert_called_once_with(
        main.check_and_respond_to_tasks,
        "interval",
        seconds=123,
        args=[mock_settings],
    )
    mock_scheduler_instance.start.assert_called_once()

    # Проверяем корректное завершение работы
    mock_scheduler_instance.shutdown.assert_called_once()
