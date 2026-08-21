import os
from functools import lru_cache
from pydantic import BaseSettings, Field, ValidationError

class Settings(BaseSettings):
    """Application configuration loaded from environment variables."""
    APP_HOST: str = Field("0.0.0.0", description="Host for the ASGI server")
    APP_PORT: int = Field(8000, ge=1, le=65535, description="Port for the ASGI server")
    LOG_LEVEL: str = Field("INFO", description="Logging level")
    MAX_CONNECTIONS: int = Field(100, ge=1, description="Maximum concurrent WebSocket connections")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

@lru_cache()
def get_settings() -> Settings:
    """
    Return a cached Settings instance.
    """
    try:
        return Settings()
    except ValidationError as exc:
        raise RuntimeError(f"Invalid configuration: {exc}") from exc

settings = get_settings()