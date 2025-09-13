from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql+asyncpg://user:pass@localhost/ecommerce-cb"
    HF_TOKEN: str =""
    GEMINI_API_KEY: str=""
    QDRANT_HOST: str="localhost"
    QDRANT_PORT: int =6333
    QDRANT_API_KEY: str=""
    QDRANT_COLLECTION: str="products_collection"
    EMBEDDING_MODEL: str="all-MiniLM-L6-v2"
    BATCH_SIZE: int =64

    class Config:
        env_file = ".env"

settings = Settings()
