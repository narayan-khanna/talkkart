from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    groq_api_key: str | None = None
    host: str = "0.0.0.0"
    port: int = 8005
    bandit_epsilon: float = 0.2

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

settings = Settings()
