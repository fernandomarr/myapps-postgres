"""
Schemas Pydantic para validação e serialização de dados de Contact.

Define os contratos de dados (DTOs) para entrada e saída da API,
garantindo validação automática e documentação OpenAPI.
"""

from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class ContactBase(BaseModel):
    """
    Schema base com campos comuns de Contact.

    Utilizado como base para herança de outros schemas.
    """

    name: str = Field(
        ...,
        min_length=1,
        max_length=255,
        description="Nome completo do contato",
        examples=["Fernando de Lima Marra", "Maria Santos"],
    )
    phone: Optional[str] = Field(
        None,
        max_length=50,
        description="Número de telefone com código do país",
        examples=["+55 11 95250-8823", "+1 (555) 123-4567"],
    )
    email: Optional[EmailStr] = Field(
        None,
        description="Endereço de email válido",
        examples=["fernando.marra@livelo.com.br", "maria.santos@company.com"],
    )

    @field_validator("name")
    @classmethod
    def validate_name(cls, v: str) -> str:
        """
        Valida e normaliza o campo name.

        Args:
            v: Valor do campo name

        Returns:
            str: Nome normalizado (sem espaços extras)

        Raises:
            ValueError: Se o nome estiver vazio após normalização
        """
        v = v.strip()
        if not v:
            raise ValueError("Nome não pode ser vazio ou conter apenas espaços")
        return v

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, v: Optional[str]) -> Optional[str]:
        """
        Valida e normaliza o campo phone.

        Args:
            v: Valor do campo phone

        Returns:
            Optional[str]: Telefone normalizado ou None
        """
        if v is not None:
            v = v.strip()
            if not v:
                return None
        return v

    model_config = ConfigDict(
        str_strip_whitespace=True,
        validate_assignment=True,
    )


class ContactCreate(ContactBase):
    """
    Schema para criação de um novo contato.

    Utilizado no endpoint POST /contacts.
    Herda todos os campos de ContactBase.
    """

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "name": "Fernando de Lima Marra",
                "phone": "+55 11 95250-8823",
                "email": "fernando.marra@livelo.com.br",
            }
        }
    )


class ContactUpdate(BaseModel):
    """
    Schema para atualização parcial de um contato existente.

    Todos os campos são opcionais, permitindo atualização parcial (PATCH).
    Utilizado no endpoint PUT /contacts/{sys_id}.
    """

    name: Optional[str] = Field(
        None,
        min_length=1,
        max_length=255,
        description="Nome completo do contato",
    )
    phone: Optional[str] = Field(
        None,
        max_length=50,
        description="Número de telefone",
    )
    email: Optional[EmailStr] = Field(
        None,
        description="Endereço de email válido",
    )

    @field_validator("name")
    @classmethod
    def validate_name(cls, v: Optional[str]) -> Optional[str]:
        """
        Valida o campo name na atualização.

        Args:
            v: Valor do campo name

        Returns:
            Optional[str]: Nome normalizado

        Raises:
            ValueError: Se o nome for vazio após normalização
        """
        if v is not None:
            v = v.strip()
            if not v:
                raise ValueError("Nome não pode ser vazio ou conter apenas espaços")
        return v

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, v: Optional[str]) -> Optional[str]:
        """Normaliza o telefone."""
        if v is not None:
            v = v.strip()
            if not v:
                return None
        return v

    model_config = ConfigDict(
        str_strip_whitespace=True,
        validate_assignment=True,
        json_schema_extra={
            "example": {
                "name": "Fernando de Lima Marra Atualizado",
                "email": "joao.novo@example.com",
            }
        },
    )


class ContactResponse(ContactBase):
    """
    Schema para resposta da API contendo um contato.

    Inclui campos gerados automaticamente como sys_id e timestamps.
    Utilizado em todos os endpoints que retornam dados de contato.
    """

    sys_id: UUID = Field(
        ...,
        description="Identificador único do contato (UUID v4)",
    )
    created_at: datetime = Field(
        ...,
        description="Data e hora de criação do registro",
    )
    updated_at: datetime = Field(
        ...,
        description="Data e hora da última atualização",
    )

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "sys_id": "550e8400-e29b-41d4-a716-446655440000",
                "name": "Fernando de Lima Marra",
                "phone": "+55 11 95250-8823",
                "email": "fernando.marra@livelo.com.br",
                "created_at": "2024-01-15T10:30:00",
                "updated_at": "2024-01-15T10:30:00",
            }
        },
    )


class ContactListResponse(BaseModel):
    """
    Schema para resposta de listagem de contatos.

    Inclui metadados de paginação para facilitar navegação
    em grandes conjuntos de dados.
    """

    total: int = Field(
        ...,
        description="Número total de contatos no sistema",
        ge=0,
    )
    contacts: list[ContactResponse] = Field(
        ...,
        description="Lista de contatos",
    )

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "total": 2,
                "contacts": [
                    {
                        "sys_id": "550e8400-e29b-41d4-a716-446655440000",
                        "name": "Fernando de Lima Marra",
                        "phone": "+55 11 95250-8823",
                        "email": "fernando.marra@livelo.com.br",
                        "created_at": "2024-01-15T10:30:00",
                        "updated_at": "2024-01-15T10:30:00",
                    },
                    {
                        "sys_id": "660e8400-e29b-41d4-a716-446655440001",
                        "name": "Maria Santos",
                        "phone": "+55 11 99876-5432",
                        "email": "maria.santos@example.com",
                        "created_at": "2024-01-16T14:20:00",
                        "updated_at": "2024-01-16T14:20:00",
                    },
                ],
            }
        }
    )


class MessageResponse(BaseModel):
    """
    Schema para respostas de mensagens genéricas.

    Utilizado para confirmações, erros e mensagens informativas.
    """

    message: str = Field(
        ...,
        description="Mensagem descritiva",
    )
    detail: Optional[str] = Field(
        None,
        description="Detalhes adicionais da mensagem",
    )

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "message": "Contato excluído com sucesso",
                "detail": "O contato foi removido permanentemente do sistema",
            }
        }
    )
