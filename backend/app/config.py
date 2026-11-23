"""Application settings, read from environment variables."""
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # PostgreSQL is the target database. SQLite is accepted for quick local runs and tests.
    database_url: str = "sqlite:///./fil.db"
    secret_key: str = "dev-only-secret-change-me-before-deploying-0000"
    token_minutes: int = 120
    allowed_origins: str = "http://localhost:5173"

    # Demo behaviour
    demo_mode: bool = True              # exposes demo accounts on the login screen
    seed_on_start: bool = True          # loads synthetic data when the database is empty
    seed_language: str = "en"           # language of the synthetic free text: "en" or "fr"
    demo_password: str = "demo1234"

    # Privacy
    min_group_size: int = 5             # dashboard hides any figure based on fewer cases
    consent_notice_version: str = "2026-11-v1"
    retention_days: int = 365           # placeholder until an institution sets the real period

    # Built React app, served by FastAPI in production
    static_dir: str = "static"


@lru_cache
def get_settings() -> Settings:
    return Settings()
