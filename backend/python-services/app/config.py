"""Application configuration management"""

from pydantic_settings import BaseSettings
from typing import List
import os


class Settings(BaseSettings):
    """Application settings from environment variables"""

    # Application
    app_name: str = "Enterprise Grid Platform"
    app_version: str = "1.0.0"
    debug: bool = True
    environment: str = "development"

    # Database
    database_url: str = "sqlite+aiosqlite:///./enterprise_grid.db"
    database_echo: bool = True

    # JWT
    secret_key: str = "your-super-secret-key-change-this-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7

    # Authentication Mode
    auth_mode: str = "database"  # database or json

    # CORS
    cors_origins: List[str] = [
        "http://localhost:3000",
        "http://localhost:3001",
        "http://localhost:5173",
        "http://localhost:5172",
        "http://localhost:5174",
        "http://localhost:5175",
    ]

    # Logging
    log_level: str = "INFO"

    # Grid
    default_page_size: int = 25
    max_page_size: int = 100

    # Export
    export_max_rows: int = 50000
    export_temp_dir: str = "./temp/exports"

    # Redis
    redis_url: str = "redis://localhost:6379/0"
    enable_caching: bool = False

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


# Create global settings instance
settings = Settings()

# Create directories if they don't exist
os.makedirs(settings.export_temp_dir, exist_ok=True)
