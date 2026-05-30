import logging

from shared.logger import Logger


def test_logger_returns_configured_logger():
    log = Logger.get("tests.shared.logger")
    assert isinstance(log, logging.Logger)
    assert log.level == logging.INFO
    assert len(log.handlers) == 1


def test_logger_is_idempotent():
    log1 = Logger.get("tests.shared.logger.idempotent")
    log2 = Logger.get("tests.shared.logger.idempotent")
    assert log1 is log2
    assert len(log1.handlers) == 1


def test_logger_does_not_propagate():
    log = Logger.get("tests.shared.logger.propagate")
    assert log.propagate is False


def test_logger_formatter_includes_levelname_and_name(caplog):
    log = Logger.get("tests.shared.logger.format")
    log.info("hello")
    formatter = log.handlers[0].formatter
    assert "%(levelname)s" in formatter._fmt
    assert "%(name)s" in formatter._fmt
