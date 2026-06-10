from functools import lru_cache
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440

    ADMIN_PASSWORD_HASH: str

    POSTGRES_URL: str
    POSTGRES_USER: str = "quaestio"
    POSTGRES_PASSWORD: str
    POSTGRES_DB: str = "quaestio"

    QDRANT_URL: str = "http://localhost:6333"
    QDRANT_API_KEY: str | None = None

    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_LLM_MODEL: str = "llama3.2:3b"
    OLLAMA_SUMMARIZER_MODEL: str = "llava:7b"
    OLLAMA_EMBEDDING_MODEL: str ="qwen3-embedding:0.6b"

    DEBUG: bool = False
    ALLOWED_ORIGINS: str = "http://localhost:3000"
    MAX_FILE_SIZE_MB: int = 50

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def allowed_origins_list(self) -> List[str]:
        return [origin.strip() for origin in self.ALLOWED_ORIGINS.split(",")]


@lru_cache()
def get_settings() -> Settings:
    return Settings()
