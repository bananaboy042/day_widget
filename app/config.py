from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    widget_token: str
    database_url: str = "sqlite:///./day_widget.db"
    timezone: str = "Europe/Moscow"
    default_origin: str = "Дом"
    buffer_minutes: int = 5

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()