"""Configuration management using pydantic-settings."""

from typing import Optional
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )
    
    # Database
    database_url: str = "postgresql://postgres:postgres@localhost:5432/linkedin_agent"
    redis_url: str = "redis://localhost:6379/0"
    
    # APIs
    anthropic_api_key: Optional[str] = None
    openai_api_key: Optional[str] = None
    
    # LinkedIn
    linkedin_client_id: Optional[str] = None
    linkedin_client_secret: Optional[str] = None
    linkedin_access_token: Optional[str] = None
    
    # Application
    log_level: str = "INFO"
    environment: str = "development"
    max_drafts_per_day: int = 20
    discovery_interval_hours: int = 6
    
    # Feature Flags
    enable_auto_publish: bool = False
    enable_learning_agent: bool = True


# Global settings instance
settings = Settings()

