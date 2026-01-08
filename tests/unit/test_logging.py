"""Unit tests for logging infrastructure."""

import json
import logging
import sys
from pathlib import Path
from unittest.mock import patch

import pytest

from src.utils.logging import (
    clear_correlation_id,
    generate_correlation_id,
    get_correlation_id,
    get_logger,
    log_error,
    log_function_call,
    LoggerMixin,
    set_correlation_id,
    setup_logging,
)


class TestCorrelationID:
    """Tests for correlation ID functionality."""
    
    def test_generate_correlation_id(self):
        """Test correlation ID generation."""
        corr_id = generate_correlation_id()
        assert isinstance(corr_id, str)
        assert len(corr_id) > 0
    
    def test_set_and_get_correlation_id(self):
        """Test setting and getting correlation ID."""
        test_id = "test-correlation-id-123"
        set_correlation_id(test_id)
        assert get_correlation_id() == test_id
    
    def test_clear_correlation_id(self):
        """Test clearing correlation ID."""
        set_correlation_id("test-id")
        clear_correlation_id()
        assert get_correlation_id() is None


class TestLoggingSetup:
    """Tests for logging setup."""
    
    def test_setup_logging_console_only(self):
        """Test logging setup with console only."""
        logger = setup_logging(log_level="DEBUG", log_dir=None)
        assert logger.level == logging.DEBUG
        assert len(logger.handlers) == 1
        assert isinstance(logger.handlers[0], logging.StreamHandler)
    
    def test_setup_logging_with_file(self, tmp_path):
        """Test logging setup with file output."""
        log_dir = tmp_path / "logs"
        logger = setup_logging(
            log_level="INFO",
            log_dir=log_dir,
            log_file="test.log"
        )
        assert logger.level == logging.INFO
        assert len(logger.handlers) == 2  # Console + File
        assert log_dir.exists()
        assert (log_dir / "test.log").exists()
    
    def test_log_output_is_json(self, capsys):
        """Test that log output is in JSON format."""
        setup_logging(log_level="INFO", log_dir=None)
        logger = get_logger(__name__)
        logger.info("Test message", extra={"test_key": "test_value"})
        
        captured = capsys.readouterr()
        output = captured.out.strip()
        
        # Get the last line (our test message, not the setup message)
        lines = [line for line in output.split("\n") if line.strip()]
        test_line = lines[-1] if lines else output
        
        # Should be valid JSON
        log_data = json.loads(test_line)
        assert log_data["message"] == "Test message"
        assert log_data["test_key"] == "test_value"
        assert "timestamp" in log_data
        assert "level" in log_data


class TestLoggerUtilities:
    """Tests for logger utility functions."""
    
    def test_get_logger(self):
        """Test getting a logger instance."""
        logger = get_logger("test.module")
        assert isinstance(logger, logging.Logger)
        assert logger.name == "test.module"
    
    def test_log_function_call(self):
        """Test log_function_call helper."""
        context = log_function_call("test_function", arg1="value1", arg2=2)
        assert context["function"] == "test_function"
        assert context["arg1"] == "value1"
        assert context["arg2"] == 2
    
    def test_log_error(self, capsys):
        """Test log_error helper."""
        setup_logging(log_level="ERROR", log_dir=None)
        logger = get_logger(__name__)
        
        error = ValueError("Test error")
        log_error(logger, error, context={"test_context": "value"})
        
        captured = capsys.readouterr()
        output = captured.out.strip()
        
        # Get the last line (our test message, not the setup message)
        lines = [line for line in output.split("\n") if line.strip()]
        test_line = lines[-1] if lines else output
        
        log_data = json.loads(test_line)
        assert log_data["error_type"] == "ValueError"
        assert log_data["error_message"] == "Test error"
        assert log_data["test_context"] == "value"
    
    def test_logger_mixin(self):
        """Test LoggerMixin."""
        class TestClass(LoggerMixin):
            pass
        
        instance = TestClass()
        assert isinstance(instance.logger, logging.Logger)
        assert "TestClass" in instance.logger.name


class TestCorrelationIDInLogs:
    """Tests for correlation ID in log output."""
    
    def test_correlation_id_in_logs(self, capsys):
        """Test that correlation ID appears in log output."""
        setup_logging(log_level="INFO", log_dir=None)
        logger = get_logger(__name__)
        
        corr_id = set_correlation_id("test-correlation-123")
        logger.info("Test message")
        
        captured = capsys.readouterr()
        output = captured.out.strip()
        
        # Get the last line (our test message, not the setup message)
        lines = [line for line in output.split("\n") if line.strip()]
        test_line = lines[-1] if lines else output
        
        log_data = json.loads(test_line)
        assert log_data["correlation_id"] == "test-correlation-123"
    
    def test_no_correlation_id_defaults(self, capsys):
        """Test that logs have default correlation ID when not set."""
        setup_logging(log_level="INFO", log_dir=None)
        logger = get_logger(__name__)
        clear_correlation_id()
        
        logger.info("Test message")
        
        captured = capsys.readouterr()
        output = captured.out.strip()
        
        # Get the last line (our test message, not the setup message)
        lines = [line for line in output.split("\n") if line.strip()]
        test_line = lines[-1] if lines else output
        
        log_data = json.loads(test_line)
        assert log_data["correlation_id"] == "no-correlation-id"
