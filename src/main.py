"""Application entry point for LinkedIn Autonomous Posting Agent."""

import asyncio
from pathlib import Path

from src.config import settings
from src.utils.logging import setup_logging, get_logger

# Initialize logging
logger = setup_logging(
    log_level=settings.log_level,
    log_dir=Path(settings.log_dir) if settings.log_dir else None,
    log_file=settings.log_file,
    max_bytes=settings.log_max_bytes,
    backup_count=settings.log_backup_count,
    context={
        "environment": settings.environment.value,
        "app": "linkedin-agent",
    },
)

# Get module logger
logger = get_logger(__name__)


async def main() -> None:
    """Main entry point for the application."""
    logger.info(
        "Starting LinkedIn Autonomous Posting Agent",
        extra={
            "environment": settings.environment.value,
            "api_host": settings.api_host,
            "api_port": settings.api_port,
        }
    )
    # TODO: Initialize agents and start workflow
    pass


if __name__ == "__main__":
    asyncio.run(main())

