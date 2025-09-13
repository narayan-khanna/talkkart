from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache

class Settings(BaseSettings):
    app_name: str = "OrderService"
    env: str = "development"
    host: str = "0.0.0.0"
    port: int = 8001

    # Provide a default value to satisfy the linter
    database_url: str = "sqlite:///./default.db"

    log_level: str = "INFO"
    allowed_origins: str = "http://localhost,http://localhost:3000"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8"
    )

@lru_cache
def get_settings():
    return Settings()
