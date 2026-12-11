from functools import lru_cache

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    APP_NAME: str = "Smart Subscription Management System"
    ENVIRONMENT: str = "development"
    FRONTEND_URL: str = "http://localhost:5173"

    POSTGRES_USER: str = "sss_user"
    POSTGRES_PASSWORD: str = "sss_password"
    POSTGRES_DB: str = "smart_subscription"
    POSTGRES_HOST: str = "localhost"
    POSTGRES_PORT: int = 5432
    DATABASE_URL: str = "postgresql+psycopg2://sss_user:sss_password@localhost:5432/smart_subscription"

    SECRET_KEY: str = "change-me-to-a-long-random-string"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440

    SMTP_HOST: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""
    EMAIL_FROM: str = ""

    SCHEDULER_ENABLED: bool = True
    REMINDER_CHECK_INTERVAL_MINUTES: int = 60

    APP_TIMEZONE: str = "Asia/Kolkata"

    @model_validator(mode="after")
    def _check_production_secrets(self):
        if self.ENVIRONMENT == "production":
            if self.SECRET_KEY == "change-me-to-a-long-random-string" or len(self.SECRET_KEY) < 32:
                raise ValueError("SECRET_KEY must be set to a strong random value (>=32 chars) in production")
            if "localhost" in self.DATABASE_URL or "sss_password" in self.DATABASE_URL:
                raise ValueError("DATABASE_URL still points to local/dev credentials in production")
        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
