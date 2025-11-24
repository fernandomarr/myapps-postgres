"""
Configuração de fixtures para testes.

Define fixtures compartilhadas entre todos os testes,
incluindo banco de dados de teste e cliente HTTP.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.database import Base, get_db
from app.models.contact_model import Contact
from main import app

# URL do banco de dados de teste (SQLite em memória)
SQLALCHEMY_TEST_DATABASE_URL = "sqlite:///./test.db"

# Criar engine de teste
test_engine = create_engine(
    SQLALCHEMY_TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},  # Necessário para SQLite
)

# Session factory para testes
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)


@pytest.fixture(scope="function")
def db_session() -> Session:
    """
    Fixture que fornece uma sessão de banco de dados de teste.

    Cria todas as tabelas antes do teste e remove após o teste.
    Cada teste recebe uma sessão limpa e isolada.

    Yields:
        Session: Sessão SQLAlchemy de teste
    """
    # Criar todas as tabelas
    Base.metadata.create_all(bind=test_engine)

    # Criar sessão
    session = TestingSessionLocal()

    try:
        yield session
    finally:
        session.close()
        # Dropar todas as tabelas após o teste
        Base.metadata.drop_all(bind=test_engine)


@pytest.fixture(scope="function")
def client(db_session: Session) -> TestClient:
    """
    Fixture que fornece um cliente HTTP de teste.

    Sobrescreve a dependência get_db para usar o banco de teste.

    Args:
        db_session: Sessão de banco de dados de teste

    Returns:
        TestClient: Cliente HTTP configurado para testes
    """

    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    # Limpar overrides após o teste
    app.dependency_overrides.clear()


@pytest.fixture
def sample_contact_data() -> dict:
    """
    Fixture que fornece dados de exemplo para criar um contato.

    Returns:
        dict: Dados válidos de contato
    """
    return {
        "name": "Fernando de Lima Marra",
        "phone": "+55 11 95250-8823",
        "email": "fernando.marra@livelo.com.br",
    }


@pytest.fixture
def sample_contact_data_minimal() -> dict:
    """
    Fixture que fornece dados mínimos para criar um contato.

    Returns:
        dict: Dados mínimos válidos de contato
    """
    return {
        "name": "Maria Santos",
    }


@pytest.fixture
def create_contact(db_session: Session):
    """
    Fixture factory para criar contatos no banco de teste.

    Args:
        db_session: Sessão de banco de dados de teste

    Returns:
        callable: Função para criar contatos
    """

    def _create_contact(
        name: str = "Test User",
        phone: str = None,
        email: str = None,
    ) -> Contact:
        """
        Cria um contato no banco de teste.

        Args:
            name: Nome do contato
            phone: Telefone (opcional)
            email: Email (opcional)

        Returns:
            Contact: Contato criado
        """
        contact = Contact(name=name, phone=phone, email=email)
        db_session.add(contact)
        db_session.commit()
        db_session.refresh(contact)
        return contact

    return _create_contact


@pytest.fixture
def multiple_contacts(create_contact):
    """
    Fixture que cria múltiplos contatos para testes de listagem.

    Args:
        create_contact: Fixture factory de contatos

    Returns:
        list[Contact]: Lista de contatos criados
    """
    contacts = [
        create_contact(name="Ana Silva", email="ana@example.com", phone="+55 11 91111-1111"),
        create_contact(name="Bruno Costa", email="bruno@example.com", phone="+55 11 92222-2222"),
        create_contact(name="Carlos Lima", email="carlos@example.com"),
        create_contact(name="Diana Souza", phone="+55 11 93333-3333"),
        create_contact(name="Eduardo Santos"),
    ]
    return contacts
