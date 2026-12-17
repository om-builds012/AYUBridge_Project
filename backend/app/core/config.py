from functools import lru_cache
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(".env", "../.env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    APP_NAME: str = "AYUBridge"
    APP_ENV: str = "development"
    DEBUG: bool = False
    API_V1_PREFIX: str = "/api"

    # Security
    SECRET_KEY: str = "ayubridge-dev-only-secret-change-in-production-min-32-bytes"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    # CORS
    CORS_ORIGINS: str = "http://localhost:5173,http://localhost:3000,http://127.0.0.1:5173"

    # Rate limiting
    RATE_LIMIT_PER_MINUTE: int = 120

    # Database (PostgreSQL in production/Docker; SQLite supported for local non-Docker demo/testing)
    DATABASE_URL: str = "sqlite:///./ayubridge_demo.db"

    # Demo seeding
    SEED_DEMO_DATA: bool = True
    DEMO_ADMIN_EMAIL: str = "admin@ayubridge.dev"
    DEMO_ADMIN_PASSWORD: str = "ChangeMeAdmin123!"
    DEMO_USER_EMAIL: str = "practitioner@ayubridge.dev"
    DEMO_USER_PASSWORD: str = "ChangeMeUser123!"

    # WHO ICD-11 API
    WHO_ICD11_CLIENT_ID: str = ""
    WHO_ICD11_CLIENT_SECRET: str = ""
    WHO_ICD11_TOKEN_URL: str = "https://icdaccessmanagement.who.int/connect/token"
    WHO_ICD11_API_BASE_URL: str = "https://id.who.int/icd"
    WHO_ICD11_RELEASE_ID: str = "2024-01"
    WHO_ICD11_LINEARIZATION: str = "mms"
    WHO_ICD11_TIMEOUT_SECONDS: int = 10
    WHO_ICD11_CACHE_TTL_SECONDS: int = 3600

    # NAMASTE integration
    NAMASTE_DATASET_PATH: str = ""
    NAMASTE_ALLOW_DEMO_DATASET: bool = True

    @property
    def cors_origins_list(self) -> List[str]:
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]

    @property
    def who_live_configured(self) -> bool:
        return bool(self.WHO_ICD11_CLIENT_ID.strip() and self.WHO_ICD11_CLIENT_SECRET.strip())


@lru_cache()
def get_settings() -> Settings:
    return Settings()
