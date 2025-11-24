"""
Configuração centralizada do sistema de logging.

Utiliza Loguru para logging estruturado, colorido e com
melhor rastreamento de erros que o logging padrão do Python.
"""

import sys
from pathlib import Path

from loguru import logger

from app.core.config import settings


def setup_logging() -> None:
    """
    Configura o sistema de logging da aplicação.

    Remove handlers padrão e adiciona configuração customizada com:
    - Output colorido no console
    - Rotação de arquivos de log
    - Formato estruturado com contexto completo
    - Diferentes níveis de log baseados no ambiente
    """
    # Remove handlers padrão
    logger.remove()

    # Configuração para console (desenvolvimento)
    logger.add(
        sys.stdout,
        format=settings.LOG_FORMAT,
        level=settings.LOG_LEVEL,
        colorize=True,
        backtrace=True,
        diagnose=settings.DEBUG,
    )

    # Configuração para arquivo de logs (produção)
    log_path = Path("logs")
    log_path.mkdir(exist_ok=True)

    # Log geral da aplicação
    logger.add(
        log_path / "alpha-contacts.log",
        rotation="500 MB",
        retention="10 days",
        compression="zip",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
        level="INFO",
        backtrace=True,
        diagnose=False,
    )

    # Log específico para erros
    logger.add(
        log_path / "errors.log",
        rotation="100 MB",
        retention="30 days",
        compression="zip",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
        level="ERROR",
        backtrace=True,
        diagnose=True,
    )

    logger.info(f"Logging configurado - Nível: {settings.LOG_LEVEL} | Ambiente: {settings.APP_ENV}")


def get_logger(name: str) -> logger:
    """
    Factory para obter logger contextualizado.

    Args:
        name: Nome do módulo ou contexto do logger

    Returns:
        logger: Instância do Loguru logger com contexto

    Example:
        ```python
        from app.core.logging_config import get_logger

        logger = get_logger(__name__)
        logger.info("Processando contato")
        ```
    """
    return logger.bind(context=name)
