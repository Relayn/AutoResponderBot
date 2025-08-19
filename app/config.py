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


class BehaviorSettings(BaseModel):
    """Настройки, имитирующие поведение человека."""

    min_delay_seconds: float = 5.0
    max_delay_seconds: float = 15.0


class BotSettings(BaseModel):
    """Общие настройки логики бота."""

    filters: FilterSettings = Field(default_factory=FilterSettings)
    scheduler: SchedulerSettings = Field(default_factory=SchedulerSettings)
    behavior: BehaviorSettings = Field(default_factory=BehaviorSettings)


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
        yaml_file_encoding="utf-8",
    )

    # Настройки из .env
    TELEGRAM_BOT_TOKEN: SecretStr
    DATABASE_URL: str = "sqlite:///bot_database.db"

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
        """
        Определяем источники и приоритет загрузки конфигурации.

        Порядок:
        1. Аргументы инициализации (для тестов).
        2. Переменные окружения.
        3. .env файл.
        4. config.yaml файл.
        5. Файлы секретов Docker.
        """
        return (
            init_settings,
            env_settings,
            dotenv_settings,
            YamlConfigSettingsSource(settings_cls),
            file_secret_settings,
        )
