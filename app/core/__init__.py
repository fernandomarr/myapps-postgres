"""Core module - Configurações centralizadas da aplicação."""

from app.core.config import get_settings, settings
from app.core.database import Base, SessionLocal, engine, get_db
from app.core.logging_config import get_logger, setup_logging

__all__ = [
    "settings",
    "get_settings",
    "engine",
    "SessionLocal",
    "Base",
    "get_db",
    "setup_logging",
    "get_logger",
]
