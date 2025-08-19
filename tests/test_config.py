"""Тесты для модуля конфигурации приложения."""

import pytest
from pydantic import ValidationError

# Импортируем сам класс, а не созданный экземпляр
from app.config import Settings


@pytest.fixture
def minimal_config_yaml(tmp_path):
    """Фикстура для создания минимально необходимого config.yaml."""
    config_content = """
    bot:
      scheduler:
        interval_seconds: 100
      filters:
        keywords: ["default"]
        block_keywords: []
    """
    config_file = tmp_path / "minimal_config.yaml"
    config_file.write_text(config_content, encoding="utf-8")
    return config_file


def test_load_settings_from_env(monkeypatch, minimal_config_yaml):
    """
    Проверяет успешную загрузку токена из окружения при наличии
    минимальной конфигурации из yaml.
    """
    test_token = "12345:test-token-value"
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", test_token)

    # Патчим model_config, чтобы указать путь к нашему временному yaml
    monkeypatch.setitem(Settings.model_config, "yaml_file", minimal_config_yaml)

    settings = Settings(_env_file=None)

    assert settings.TELEGRAM_BOT_TOKEN.get_secret_value() == test_token
    assert settings.bot.scheduler.interval_seconds == 100
    assert test_token not in repr(settings)


def test_missing_env_variable_raises_error(monkeypatch, minimal_config_yaml):
    """
    Проверяет, что Pydantic вызывает ошибку при отсутствии переменной,
    даже если yaml-конфигурация присутствует.
    """
    monkeypatch.delenv("TELEGRAM_BOT_TOKEN", raising=False)
    monkeypatch.setitem(Settings.model_config, "yaml_file", minimal_config_yaml)

    with pytest.raises(ValidationError) as exc_info:
        Settings(_env_file=None)

    # Убедимся, что ошибка именно из-за отсутствия токена
    assert "TELEGRAM_BOT_TOKEN" in str(exc_info.value)


def test_load_settings_from_yaml_and_env(monkeypatch, tmp_path):
    """
    Проверяет, что настройки корректно загружаются одновременно
    из .env (через monkeypatch) и кастомного config.yaml.
    """
    test_token = "12345:yaml-test-token"
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", test_token)

    config_content = """
    bot:
      scheduler:
        interval_seconds: 999
      filters:
        keywords: ["test_keyword_1", "test_keyword_2"]
        block_keywords: ["test_block_1"]
    """
    config_file = tmp_path / "test_config.yaml"
    config_file.write_text(config_content, encoding="utf-8")

    # Патчим model_config, чтобы указать путь к нашему временному yaml
    monkeypatch.setitem(Settings.model_config, "yaml_file", config_file)

    settings = Settings(_env_file=None)

    assert settings.TELEGRAM_BOT_TOKEN.get_secret_value() == test_token
    assert settings.bot.scheduler.interval_seconds == 999
    assert settings.bot.filters.keywords == ["test_keyword_1", "test_keyword_2"]
    assert settings.bot.filters.block_keywords == ["test_block_1"]
