"""
Configurações centralizadas do microserviço alpha-contacts.

Este módulo gerencia todas as configurações da aplicação através de
variáveis de ambiente, garantindo segurança e flexibilidade.
"""

from functools import lru_cache
from typing import Optional

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Classe de configurações da aplicação.

    Utiliza Pydantic Settings para validação e carregamento automático
    de variáveis de ambiente a partir do arquivo .env
    """

    # Configurações da aplicação
    APP_NAME: str = "alpha-contacts"
    APP_VERSION: str = "1.0.0"
    APP_ENV: str = "development"
    DEBUG: bool = True

    # Configurações do servidor
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    # Configurações do banco de dados
    DATABASE_URL: str = "postgresql://postgres:postgres@localhost:5432/alpha_contacts"
    DATABASE_ECHO: bool = False

    # Pool de conexões
    DB_POOL_SIZE: int = 5
    DB_MAX_OVERFLOW: int = 10
    DB_POOL_TIMEOUT: int = 30
    DB_POOL_RECYCLE: int = 1800

    # Configurações de logging
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>"

    # CORS - Configuração para produção
    CORS_ORIGINS: list[str] = [
        "http://localhost:3000",
        "http://localhost:8000",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:8000",
    ]
    CORS_ALLOW_CREDENTIALS: bool = True
    CORS_ALLOW_METHODS: list[str] = ["*"]
    CORS_ALLOW_HEADERS: list[str] = ["*"]

    # API
    API_V1_PREFIX: str = "/api/v1"

    # Paginação
    DEFAULT_PAGE_SIZE: int = 50
    MAX_PAGE_SIZE: int = 100

    # Configuração do Pydantic Settings
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore"
    )

    @property
    def database_url_async(self) -> str:
        """
        Retorna a URL do banco de dados para uso assíncrono.

        Returns:
            str: URL do banco de dados formatada para async
        """
        return self.DATABASE_URL.replace("postgresql://", "postgresql+asyncpg://")

    def get_log_config(self) -> dict:
        """
        Retorna configuração estruturada para o sistema de logs.

        Returns:
            dict: Dicionário com configurações de logging
        """
        return {
            "level": self.LOG_LEVEL,
            "format": self.LOG_FORMAT,
            "colorize": True,
            "backtrace": True,
            "diagnose": True,
        }


@lru_cache()
def get_settings() -> Settings:
    """
    Factory function para obter instância singleton das configurações.

    Utiliza lru_cache para garantir que apenas uma instância seja criada,
    melhorando performance e evitando múltiplas leituras do arquivo .env

    Returns:
        Settings: Instância singleton das configurações
    """
    return Settings()


# Instância global das configurações
settings = get_settings()
