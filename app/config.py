"""Модуль для управления конфигурацией приложения."""

from pydantic import BaseModel, Field, SecretStr
from pydantic_settings import (
    BaseSettings,
    PydanticBaseSettingsSource,
    SettingsConfigDict,
    YamlConfigSettingsSource,
)

# --- Модели для config.yaml ---


class FilterSettings(BaseModel):
    """Настройки фильтрации задач."""

    keywords: list[str] = Field(default_factory=list)
    block_keywords: list[str] = Field(default_factory=list)


class SchedulerSettings(BaseModel):
    """Настройки планировщика."""

    interval_seconds: int = 300


class BotSettings(BaseModel):
    """Общие настройки логики бота."""

    filters: FilterSettings = Field(default_factory=FilterSettings)
    scheduler: SchedulerSettings = Field(default_factory=SchedulerSettings)


# --- Основная модель настроек ---


class Settings(BaseSettings):
    """
    Класс для хранения и валидации настроек приложения.

    Загружает настройки из следующих источников (в порядке приоритета):
    1. Переменные окружения.
    2. .env файл (для секретов).
    3. config.yaml (для логики бота).
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        yaml_file="config.yaml",
    )

    # Настройки из .env
    TELEGRAM_BOT_TOKEN: SecretStr

    # Настройки из config.yaml
    bot: BotSettings

    @classmethod
    def settings_customise_sources(
        cls,
        settings_cls: type[BaseSettings],
        init_settings: PydanticBaseSettingsSource,
        env_settings: PydanticBaseSettingsSource,
        dotenv_settings: PydanticBaseSettingsSource,
        file_secret_settings: PydanticBaseSettingsSource,
    ) -> tuple[PydanticBaseSettingsSource, ...]:
        """Определяем источники конфигурации."""
        return (
            env_settings,
            dotenv_settings,
            YamlConfigSettingsSource(settings_cls),
        )
