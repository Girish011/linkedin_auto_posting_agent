"""Structured logging configuration with JSON output, rotation, and correlation IDs."""

import logging
import sys
import uuid
from contextvars import ContextVar
from logging.handlers import RotatingFileHandler
from pathlib import Path
from typing import Any, Dict, Optional

from pythonjsonlogger import jsonlogger

# Context variable for correlation ID (request tracking)
correlation_id: ContextVar[Optional[str]] = ContextVar("correlation_id", default=None)


class CorrelationIDFilter(logging.Filter):
    """Logging filter to add correlation ID to log records."""

    def filter(self, record: logging.LogRecord) -> bool:
        """Add correlation ID to log record."""
        record.correlation_id = correlation_id.get() or "no-correlation-id"
        return True


class ContextFilter(logging.Filter):
    """Logging filter to add additional context to log records."""

    def __init__(self, context: Optional[Dict[str, Any]] = None):
        """Initialize context filter.
        
        Args:
            context: Additional context to add to all log records
        """
        super().__init__()
        self.context = context or {}

    def filter(self, record: logging.LogRecord) -> bool:
        """Add context fields to log record."""
        for key, value in self.context.items():
            setattr(record, key, value)
        return True


def generate_correlation_id() -> str:
    """Generate a new correlation ID.
    
    Returns:
        UUID string for correlation tracking
    """
    return str(uuid.uuid4())


def set_correlation_id(corr_id: Optional[str] = None) -> str:
    """Set correlation ID for current context.
    
    Args:
        corr_id: Optional correlation ID. If None, generates a new one.
        
    Returns:
        The correlation ID that was set
    """
    if corr_id is None:
        corr_id = generate_correlation_id()
    correlation_id.set(corr_id)
    return corr_id


def get_correlation_id() -> Optional[str]:
    """Get current correlation ID.
    
    Returns:
        Current correlation ID or None
    """
    return correlation_id.get()


def clear_correlation_id() -> None:
    """Clear correlation ID from current context."""
    correlation_id.set(None)


def setup_logging(
    log_level: str = "INFO",
    log_dir: Optional[Path] = None,
    log_file: Optional[str] = None,
    max_bytes: int = 10 * 1024 * 1024,  # 10MB
    backup_count: int = 5,
    context: Optional[Dict[str, Any]] = None,
) -> logging.Logger:
    """Configure structured JSON logging.
    
    Args:
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_dir: Directory for log files. If None, logs only to stdout
        log_file: Name of log file. If None, uses 'app.log'
        max_bytes: Maximum size of log file before rotation
        backup_count: Number of backup log files to keep
        context: Additional context to add to all log records
        
    Returns:
        Configured root logger
    """
    # Get root logger
    logger = logging.getLogger()
    
    # Clear any existing handlers
    logger.handlers.clear()
    
    # Set log level
    numeric_level = getattr(logging, log_level.upper(), logging.INFO)
    logger.setLevel(numeric_level)
    
    # Create JSON formatter
    formatter = jsonlogger.JsonFormatter(
        "%(asctime)s %(levelname)s %(name)s %(message)s",
        rename_fields={"levelname": "level", "asctime": "timestamp"},
        timestamp=True,
    )
    
    # Console handler (always add)
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(numeric_level)
    console_handler.setFormatter(formatter)
    
    # Add correlation ID filter
    correlation_filter = CorrelationIDFilter()
    console_handler.addFilter(correlation_filter)
    
    # Add context filter if provided
    if context:
        context_filter = ContextFilter(context)
        console_handler.addFilter(context_filter)
    
    logger.addHandler(console_handler)
    
    # File handler with rotation (if log_dir is provided)
    if log_dir:
        log_dir = Path(log_dir)
        log_dir.mkdir(parents=True, exist_ok=True)
        
        if log_file is None:
            log_file = "app.log"
        
        log_path = log_dir / log_file
        
        file_handler = RotatingFileHandler(
            log_path,
            maxBytes=max_bytes,
            backupCount=backup_count,
            encoding="utf-8",
        )
        file_handler.setLevel(numeric_level)
        file_handler.setFormatter(formatter)
        
        # Add filters to file handler too
        file_handler.addFilter(correlation_filter)
        if context:
            file_handler.addFilter(context_filter)
        
        logger.addHandler(file_handler)
        logger.info(
            "Logging to file configured",
            extra={"log_file": str(log_path), "max_bytes": max_bytes, "backup_count": backup_count}
        )
    
    # Configure third-party loggers
    _configure_third_party_loggers(numeric_level)
    
    logger.info(
        "Logging configured",
        extra={
            "log_level": log_level,
            "log_to_file": log_dir is not None,
            "handlers": len(logger.handlers),
        }
    )
    
    return logger


def _configure_third_party_loggers(level: int) -> None:
    """Configure logging levels for third-party libraries.
    
    Args:
        level: Logging level to set
    """
    # Reduce noise from third-party libraries
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("httpcore").setLevel(logging.WARNING)
    logging.getLogger("urllib3").setLevel(logging.WARNING)
    logging.getLogger("asyncio").setLevel(logging.WARNING)
    logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)
    logging.getLogger("celery").setLevel(logging.INFO)
    
    # Keep our application loggers at the specified level
    logging.getLogger("src").setLevel(level)


def get_logger(name: str) -> logging.Logger:
    """Get a logger instance for a module.
    
    Args:
        name: Logger name (typically __name__)
        
    Returns:
        Logger instance
    """
    return logging.getLogger(name)


class LoggerMixin:
    """Mixin class to add logging capability to any class."""
    
    @property
    def logger(self) -> logging.Logger:
        """Get logger for this class."""
        return logging.getLogger(self.__class__.__module__ + "." + self.__class__.__name__)


def log_function_call(func_name: str, **kwargs: Any) -> Dict[str, Any]:
    """Create a log context dictionary for function calls.
    
    Args:
        func_name: Name of the function being called
        **kwargs: Additional context to log
        
    Returns:
        Dictionary suitable for logging extra parameter
    """
    return {
        "function": func_name,
        **kwargs,
    }


def log_error(
    logger: logging.Logger,
    error: Exception,
    context: Optional[Dict[str, Any]] = None,
    level: int = logging.ERROR,
) -> None:
    """Log an error with full context.
    
    Args:
        logger: Logger instance
        error: Exception to log
        context: Additional context
        level: Logging level (default: ERROR)
    """
    extra = {
        "error_type": type(error).__name__,
        "error_message": str(error),
        **(context or {}),
    }
    
    logger.log(
        level,
        f"Error: {type(error).__name__}: {str(error)}",
        extra=extra,
        exc_info=True,
    )
