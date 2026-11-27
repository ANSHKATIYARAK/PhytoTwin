"""Structured logging setup for PhytoTwin."""

from __future__ import annotations

import logging

from .config import Settings


def get_logger(name: str = "phytoTwin") -> logging.Logger:
    """Return a configured module logger without duplicating handlers."""
    logger = logging.getLogger(name)
    if not logger.handlers:
        handler = logging.StreamHandler()
        formatter = logging.Formatter("%(asctime)s | %(levelname)-7s | %(name)s | %(message)s")
        handler.setFormatter(formatter)
        logger.addHandler(handler)
    logger.setLevel(getattr(logging, Settings().LOG_LEVEL.upper(), logging.INFO))
    return logger


logger = get_logger()
