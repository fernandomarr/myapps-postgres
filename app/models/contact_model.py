"""
Modelo de dados para a entidade Contact.

Define a estrutura da tabela tbl_alpha_contacts no PostgreSQL
utilizando SQLAlchemy ORM.
"""

import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import Column, DateTime, String
from sqlalchemy.dialects.postgresql import UUID

from app.core.database import Base


class Contact(Base):
    """
    Modelo ORM para a entidade Contact.

    Representa um contato no sistema com informações básicas.
    Preparado para expansão futura de campos.

    Attributes:
        sys_id: Identificador único (UUID v4)
        name: Nome completo do contato
        phone: Número de telefone (opcional)
        email: Endereço de email (opcional)
        created_at: Data/hora de criação do registro
        updated_at: Data/hora da última atualização
    """

    __tablename__ = "tbl_alpha_contacts"

    # Chave primária UUID
    sys_id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        unique=True,
        nullable=False,
        index=True,
        comment="Identificador único do contato (UUID v4)",
    )

    # Campos obrigatórios
    name = Column(
        String(255),
        nullable=False,
        index=True,
        comment="Nome completo do contato",
    )

    # Campos opcionais
    phone = Column(
        String(50),
        nullable=True,
        comment="Número de telefone com código do país",
    )

    email = Column(
        String(255),
        nullable=True,
        index=True,
        comment="Endereço de email",
    )

    # Timestamps automáticos
    created_at = Column(
        DateTime,
        default=datetime.utcnow,
        nullable=False,
        comment="Data e hora de criação do registro",
    )

    updated_at = Column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False,
        comment="Data e hora da última atualização",
    )

    def __repr__(self) -> str:
        """
        Representação em string do objeto Contact.

        Returns:
            str: Representação legível do contato
        """
        return f"<Contact(sys_id={self.sys_id}, name='{self.name}', email='{self.email}')>"

    def to_dict(self) -> dict:
        """
        Converte o modelo para dicionário.

        Útil para serialização e logging.

        Returns:
            dict: Representação em dicionário do contato
        """
        return {
            "sys_id": str(self.sys_id),
            "name": self.name,
            "phone": self.phone,
            "email": self.email,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    @property
    def display_name(self) -> str:
        """
        Retorna o nome de exibição do contato.

        Returns:
            str: Nome formatado para exibição
        """
        return self.name.strip().title()

    @property
    def has_email(self) -> bool:
        """
        Verifica se o contato possui email cadastrado.

        Returns:
            bool: True se email está presente e válido
        """
        return bool(self.email and len(self.email.strip()) > 0)

    @property
    def has_phone(self) -> bool:
        """
        Verifica se o contato possui telefone cadastrado.

        Returns:
            bool: True se telefone está presente e válido
        """
        return bool(self.phone and len(self.phone.strip()) > 0)
