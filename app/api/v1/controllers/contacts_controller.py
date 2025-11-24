"""
Controller para endpoints de Contact.

Implementa os handlers HTTP para operações CRUD de contatos,
delegando lógica de negócio para a camada de serviço.
"""

from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from loguru import logger
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.contact_schema import (
    ContactCreate,
    ContactListResponse,
    ContactResponse,
    ContactUpdate,
    MessageResponse,
)
from app.services.contact_service import ContactService

router = APIRouter(prefix="/contacts", tags=["Contacts"])


@router.post(
    "",
    response_model=ContactResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Criar novo contato",
    description="Cria um novo contato no sistema com os dados fornecidos",
    responses={
        201: {
            "description": "Contato criado com sucesso",
            "model": ContactResponse,
        },
        400: {
            "description": "Dados inválidos ou email já cadastrado",
            "content": {
                "application/json": {
                    "example": {"detail": "Email joao@example.com já está cadastrado"}
                }
            },
        },
        422: {
            "description": "Erro de validação dos dados",
        },
    },
)
def create_contact(
    contact_data: ContactCreate,
    db: Session = Depends(get_db),
) -> ContactResponse:
    """
    Cria um novo contato.

    Args:
        contact_data: Dados do contato a ser criado
        db: Sessão do banco de dados (injetada)

    Returns:
        ContactResponse: Contato criado com sys_id gerado

    Raises:
        HTTPException: 400 se o email já estiver cadastrado
    """
    try:
        contact = ContactService.create_contact(db, contact_data)
        logger.info(f"Contato criado via API - ID: {contact.sys_id}")
        return ContactResponse.model_validate(contact)
    except ValueError as e:
        logger.warning(f"Erro ao criar contato: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    except Exception as e:
        logger.error(f"Erro inesperado ao criar contato: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erro interno ao criar contato",
        )


@router.get(
    "",
    response_model=ContactListResponse,
    summary="Listar todos os contatos",
    description="Retorna lista paginada de todos os contatos cadastrados",
    responses={
        200: {
            "description": "Lista de contatos retornada com sucesso",
            "model": ContactListResponse,
        },
    },
)
def get_contacts(
    skip: int = Query(0, ge=0, description="Número de registros a pular (paginação)"),
    limit: int = Query(100, ge=1, le=500, description="Número máximo de registros a retornar"),
    order_by: str = Query("created_at", description="Campo para ordenação"),
    order_desc: bool = Query(True, description="Ordenar em ordem decrescente"),
    db: Session = Depends(get_db),
) -> ContactListResponse:
    """
    Lista todos os contatos com paginação.

    Args:
        skip: Número de registros a pular (offset)
        limit: Número máximo de registros a retornar
        order_by: Campo para ordenação (created_at, name, email)
        order_desc: Se True, ordena em ordem decrescente
        db: Sessão do banco de dados (injetada)

    Returns:
        ContactListResponse: Lista de contatos e metadados
    """
    try:
        contacts, total = ContactService.get_all_contacts(
            db=db,
            skip=skip,
            limit=limit,
            order_by=order_by,
            order_desc=order_desc,
        )

        logger.info(f"Listagem de contatos via API - Total: {total}, Retornados: {len(contacts)}")

        return ContactListResponse(
            total=total,
            contacts=[ContactResponse.model_validate(c) for c in contacts],
        )
    except Exception as e:
        logger.error(f"Erro ao listar contatos: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erro interno ao listar contatos",
        )


@router.get(
    "/search",
    response_model=List[ContactResponse],
    summary="Buscar contatos por nome",
    description="Busca contatos cujo nome contenha o texto fornecido (case-insensitive)",
    responses={
        200: {
            "description": "Lista de contatos encontrados",
        },
    },
)
def search_contacts(
    q: str = Query(..., min_length=1, description="Texto a buscar no nome"),
    limit: int = Query(50, ge=1, le=200, description="Número máximo de resultados"),
    db: Session = Depends(get_db),
) -> List[ContactResponse]:
    """
    Busca contatos por nome.

    Args:
        q: Texto a buscar no nome do contato
        limit: Número máximo de resultados
        db: Sessão do banco de dados (injetada)

    Returns:
        List[ContactResponse]: Lista de contatos encontrados
    """
    try:
        contacts = ContactService.search_contacts_by_name(db, q, limit)

        logger.info(f"Busca de contatos via API - Query: '{q}', Encontrados: {len(contacts)}")

        return [ContactResponse.model_validate(c) for c in contacts]
    except Exception as e:
        logger.error(f"Erro ao buscar contatos: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erro interno ao buscar contatos",
        )


@router.get(
    "/statistics",
    summary="Obter estatísticas dos contatos",
    description="Retorna estatísticas gerais sobre os contatos cadastrados",
    responses={
        200: {
            "description": "Estatísticas dos contatos",
        },
    },
)
def get_statistics(db: Session = Depends(get_db)) -> dict:
    """
    Obtém estatísticas dos contatos.

    Args:
        db: Sessão do banco de dados (injetada)

    Returns:
        dict: Estatísticas dos contatos
    """
    try:
        stats = ContactService.get_contacts_statistics(db)
        logger.info("Estatísticas de contatos obtidas via API")
        return stats
    except Exception as e:
        logger.error(f"Erro ao obter estatísticas: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erro interno ao obter estatísticas",
        )


@router.get(
    "/{sys_id}",
    response_model=ContactResponse,
    summary="Obter contato por ID",
    description="Retorna um contato específico pelo seu sys_id (UUID)",
    responses={
        200: {
            "description": "Contato encontrado",
            "model": ContactResponse,
        },
        404: {
            "description": "Contato não encontrado",
            "content": {
                "application/json": {
                    "example": {"detail": "Contato não encontrado"}
                }
            },
        },
    },
)
def get_contact(
    sys_id: UUID,
    db: Session = Depends(get_db),
) -> ContactResponse:
    """
    Obtém um contato pelo sys_id.

    Args:
        sys_id: UUID do contato
        db: Sessão do banco de dados (injetada)

    Returns:
        ContactResponse: Dados do contato

    Raises:
        HTTPException: 404 se o contato não for encontrado
    """
    try:
        contact = ContactService.get_contact_by_id(db, sys_id)

        if not contact:
            logger.warning(f"Contato não encontrado via API - ID: {sys_id}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Contato não encontrado",
            )

        logger.info(f"Contato obtido via API - ID: {sys_id}")
        return ContactResponse.model_validate(contact)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erro ao obter contato: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erro interno ao obter contato",
        )


@router.put(
    "/{sys_id}",
    response_model=ContactResponse,
    summary="Atualizar contato",
    description="Atualiza os dados de um contato existente (atualização parcial suportada)",
    responses={
        200: {
            "description": "Contato atualizado com sucesso",
            "model": ContactResponse,
        },
        400: {
            "description": "Email já cadastrado para outro contato",
        },
        404: {
            "description": "Contato não encontrado",
        },
        422: {
            "description": "Erro de validação dos dados",
        },
    },
)
def update_contact(
    sys_id: UUID,
    contact_data: ContactUpdate,
    db: Session = Depends(get_db),
) -> ContactResponse:
    """
    Atualiza um contato existente.

    Suporta atualização parcial - apenas os campos fornecidos são atualizados.

    Args:
        sys_id: UUID do contato a atualizar
        contact_data: Dados de atualização (campos opcionais)
        db: Sessão do banco de dados (injetada)

    Returns:
        ContactResponse: Contato atualizado

    Raises:
        HTTPException: 404 se o contato não for encontrado
        HTTPException: 400 se o email já estiver em uso
    """
    try:
        contact = ContactService.update_contact(db, sys_id, contact_data)

        if not contact:
            logger.warning(f"Tentativa de atualizar contato inexistente via API - ID: {sys_id}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Contato não encontrado",
            )

        logger.info(f"Contato atualizado via API - ID: {sys_id}")
        return ContactResponse.model_validate(contact)
    except ValueError as e:
        logger.warning(f"Erro ao atualizar contato: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erro inesperado ao atualizar contato: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erro interno ao atualizar contato",
        )


@router.delete(
    "/{sys_id}",
    response_model=MessageResponse,
    status_code=status.HTTP_200_OK,
    summary="Excluir contato",
    description="Remove um contato do sistema permanentemente",
    responses={
        200: {
            "description": "Contato excluído com sucesso",
            "model": MessageResponse,
        },
        404: {
            "description": "Contato não encontrado",
        },
    },
)
def delete_contact(
    sys_id: UUID,
    db: Session = Depends(get_db),
) -> MessageResponse:
    """
    Exclui um contato do sistema.

    Args:
        sys_id: UUID do contato a excluir
        db: Sessão do banco de dados (injetada)

    Returns:
        MessageResponse: Mensagem de confirmação

    Raises:
        HTTPException: 404 se o contato não for encontrado
    """
    try:
        was_deleted = ContactService.delete_contact(db, sys_id)

        if not was_deleted:
            logger.warning(f"Tentativa de excluir contato inexistente via API - ID: {sys_id}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Contato não encontrado",
            )

        logger.info(f"Contato excluído via API - ID: {sys_id}")
        return MessageResponse(
            message="Contato excluído com sucesso",
            detail=f"O contato {sys_id} foi removido permanentemente do sistema",
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erro ao excluir contato: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erro interno ao excluir contato",
        )
