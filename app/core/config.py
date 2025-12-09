from functools import lru_cache
from pydantic_settings import BaseSettings
from pydantic import Field
import os

class Settings(BaseSettings):
    PROJECT_NAME: str = "CRE Data Platform"
    ENV: str = Field("development", description="Environment: development|staging|production")
    DATABASE_URL: str = Field("sqlite:///./cre.db", description="Database URL")
    HOST: str = Field("0.0.0.0")
    PORT: int = Field(8000)
    LOG_LEVEL: str = Field("INFO")
    DEBUG: bool = Field(False)

    # Telemetry / logging flags (needed by logging.py)
    ENABLE_SENTRY: bool = False
    SENTRY_DSN: str = ""
    ENABLE_METRICS: bool = False

    # Feature flags
    FEATURE_ETL_STREAM: bool = True
    FEATURE_AI_DOCS: bool = False

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

    @property
    def resolved_database_url(self) -> str:
        return self.DATABASE_URL


@lru_cache()
def get_settings() -> Settings:
    env_file = os.getenv("ENV_FILE")
    if env_file:
        return Settings(_env_file=env_file)
    return Settings()
