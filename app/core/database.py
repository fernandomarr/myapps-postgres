"""
Configuração do banco de dados e sessões SQLAlchemy.

Este módulo gerencia a conexão com o PostgreSQL, pool de conexões
e fornece a dependência de sessão para injeção nos endpoints.
"""

from typing import Generator

from sqlalchemy import create_engine, text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import settings

# Criação do engine SQLAlchemy com pool de conexões configurado
engine = create_engine(
    settings.DATABASE_URL,
    echo=settings.DATABASE_ECHO,
    pool_size=settings.DB_POOL_SIZE,
    max_overflow=settings.DB_MAX_OVERFLOW,
    pool_timeout=settings.DB_POOL_TIMEOUT,
    pool_recycle=settings.DB_POOL_RECYCLE,
    pool_pre_ping=True,  # Verifica conexões antes de usar
)

# Factory de sessões configurada para não fazer commit/flush automático
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)

# Base declarativa para os modelos ORM
Base = declarative_base()


def get_db() -> Generator[Session, None, None]:
    """
    Dependency provider para sessões do banco de dados.

    Cria uma nova sessão SQLAlchemy para cada requisição e garante
    que ela seja fechada adequadamente após o uso, mesmo em caso de erro.

    Yields:
        Session: Sessão SQLAlchemy configurada e pronta para uso

    Example:
        ```python
        @router.get("/contacts")
        def get_contacts(db: Session = Depends(get_db)):
            return db.query(Contact).all()
        ```
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    """
    Inicializa o banco de dados criando todas as tabelas.

    Utiliza o metadata da Base para criar todas as tabelas definidas
    nos modelos. Em produção, é recomendado usar Alembic para migrações.

    Note:
        Esta função é útil para desenvolvimento e testes, mas em produção
        deve-se usar exclusivamente Alembic para gerenciar o schema.
    """
    Base.metadata.create_all(bind=engine)


def drop_db() -> None:
    """
    Remove todas as tabelas do banco de dados.

    Útil para testes e desenvolvimento. NUNCA deve ser usado em produção.

    Warning:
        Esta operação é DESTRUTIVA e remove todos os dados.
    """
    Base.metadata.drop_all(bind=engine)


def test_connection() -> bool:
    """
    Testa a conexão com o banco de dados.

    Returns:
        bool: True se a conexão foi bem-sucedida, False caso contrário

    Example:
        ```python
        if test_connection():
            print("Banco de dados conectado com sucesso!")
        ```
    """
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return True
    except Exception as e:
        print(f"Erro ao conectar ao banco de dados: {e}")
        return False
