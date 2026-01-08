"""Configuration management using pydantic-settings.

Supports environment-specific configurations (development, staging, production).
"""

from enum import Enum
from typing import Optional
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Environment(str, Enum):
    """Application environment types."""
    
    DEVELOPMENT = "development"
    STAGING = "staging"
    PRODUCTION = "production"


class Settings(BaseSettings):
    """Application settings loaded from environment variables.
    
    Supports environment-specific configurations. Settings can be overridden
    via environment variables or .env file.
    """
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
        env_ignore_empty=True,
    )
    
    # Environment
    environment: Environment = Field(
        default=Environment.DEVELOPMENT,
        description="Application environment (development, staging, production)"
    )
    
    # Database
    database_url: str = Field(
        default="postgresql://postgres:postgres@localhost:5432/linkedin_agent",
        description="PostgreSQL database connection URL"
    )
    redis_url: str = Field(
        default="redis://localhost:6379/0",
        description="Redis connection URL"
    )
    database_pool_size: int = Field(
        default=20,
        description="Database connection pool size"
    )
    database_max_overflow: int = Field(
        default=10,
        description="Database connection pool max overflow"
    )
    
    # APIs
    anthropic_api_key: Optional[str] = Field(
        default=None,
        description="Anthropic API key for Claude"
    )
    openai_api_key: Optional[str] = Field(
        default=None,
        description="OpenAI API key for GPT-4"
    )
    max_concurrent_llm_calls: int = Field(
        default=10,
        description="Maximum concurrent LLM API calls"
    )
    max_tokens_per_day: int = Field(
        default=100000,
        description="Maximum tokens per day for LLM APIs"
    )
    
    # LinkedIn
    linkedin_client_id: Optional[str] = Field(
        default=None,
        description="LinkedIn OAuth client ID"
    )
    linkedin_client_secret: Optional[str] = Field(
        default=None,
        description="LinkedIn OAuth client secret"
    )
    linkedin_access_token: Optional[str] = Field(
        default=None,
        description="LinkedIn access token"
    )
    linkedin_redirect_uri: str = Field(
        default="http://localhost:8000/auth/callback",
        description="LinkedIn OAuth redirect URI"
    )
    
    # Application
    log_level: str = Field(
        default="INFO",
        description="Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)"
    )
    log_dir: Optional[str] = Field(
        default=None,
        description="Directory for log files (None = stdout only)"
    )
    log_file: Optional[str] = Field(
        default="app.log",
        description="Name of log file"
    )
    log_max_bytes: int = Field(
        default=10 * 1024 * 1024,  # 10MB
        description="Maximum size of log file before rotation"
    )
    log_backup_count: int = Field(
        default=5,
        description="Number of backup log files to keep"
    )
    api_host: str = Field(
        default="0.0.0.0",
        description="API server host"
    )
    api_port: int = Field(
        default=8000,
        description="API server port"
    )
    max_drafts_per_day: int = Field(
        default=20,
        description="Maximum drafts to generate per day"
    )
    discovery_interval_hours: int = Field(
        default=6,
        description="Content discovery interval in hours"
    )
    
    # Feature Flags
    enable_auto_publish: bool = Field(
        default=False,
        description="Enable automatic publishing without approval"
    )
    enable_learning_agent: bool = Field(
        default=True,
        description="Enable learning agent for feedback adaptation"
    )
    
    # Performance
    redis_cache_ttl_seconds: int = Field(
        default=86400,
        description="Redis cache TTL in seconds (24 hours)"
    )
    llm_response_cache_hours: int = Field(
        default=24,
        description="LLM response cache duration in hours"
    )
    
    # Security
    secret_key: Optional[str] = Field(
        default=None,
        description="Secret key for JWT tokens and session encryption"
    )
    access_token_expire_minutes: int = Field(
        default=30,
        description="Access token expiration in minutes"
    )
    
    @field_validator("environment", mode="before")
    @classmethod
    def validate_environment(cls, v: str) -> Environment:
        """Validate and convert environment string to enum."""
        if isinstance(v, str):
            v = v.lower()
            try:
                return Environment(v)
            except ValueError:
                raise ValueError(
                    f"Invalid environment: {v}. Must be one of: "
                    f"{', '.join(e.value for e in Environment)}"
                )
        return v
    
    @field_validator("log_level")
    @classmethod
    def validate_log_level(cls, v: str) -> str:
        """Validate log level."""
        valid_levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
        if v.upper() not in valid_levels:
            raise ValueError(
                f"Invalid log_level: {v}. Must be one of: {', '.join(valid_levels)}"
            )
        return v.upper()
    
    @property
    def is_development(self) -> bool:
        """Check if running in development environment."""
        return self.environment == Environment.DEVELOPMENT
    
    @property
    def is_production(self) -> bool:
        """Check if running in production environment."""
        return self.environment == Environment.PRODUCTION
    
    @property
    def is_staging(self) -> bool:
        """Check if running in staging environment."""
        return self.environment == Environment.STAGING
    
    def get_database_url(self) -> str:
        """Get database URL with environment-specific overrides."""
        if self.is_production:
            # In production, ensure SSL is enabled
            if "sslmode" not in self.database_url:
                separator = "&" if "?" in self.database_url else "?"
                return f"{self.database_url}{separator}sslmode=require"
        return self.database_url


def get_settings() -> Settings:
    """Get application settings instance.
    
    Returns:
        Settings instance loaded from environment variables
    """
    return Settings()


# Global settings instance
settings = get_settings()

