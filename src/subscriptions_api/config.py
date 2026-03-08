"""Application settings."""

from dataclasses import dataclass
import os


@dataclass(frozen=True)
class Settings:
    """Runtime configuration for the API."""

    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./subscriptions.db")
    webhook_secret: str = os.getenv("WEBHOOK_SECRET", "dev-secret")
    app_name: str = "SaaS Subscriptions API"


def load_settings() -> Settings:
    """Load settings from the environment."""

    return Settings()

