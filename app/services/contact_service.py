"""
Service layer para lógica de negócio de Contact.

Implementa regras de negócio, validações e orquestração entre
camadas de repositório e API, mantendo controllers simples.
"""

from typing import List, Optional
from uuid import UUID

from loguru import logger
from sqlalchemy.orm import Session

from app.models.contact_model import Contact
from app.repositories.contact_repository import ContactRepository
from app.schemas.contact_schema import ContactCreate, ContactUpdate


class ContactService:
    """
    Service para operações de negócio relacionadas a Contact.

    Encapsula regras de negócio, validações e lógica de aplicação,
    mantendo controllers focados apenas em HTTP handling.
    """

    @staticmethod
    def create_contact(db: Session, contact_data: ContactCreate) -> Contact:
        """
        Cria um novo contato com validações de negócio.

        Valida se o email já existe antes de criar o contato.

        Args:
            db: Sessão SQLAlchemy ativa
            contact_data: Dados do contato a ser criado

        Returns:
            Contact: Contato criado

        Raises:
            ValueError: Se o email já estiver cadastrado

        Example:
            ```python
            try:
                contact = ContactService.create_contact(
                    db=db,
                    contact_data=ContactCreate(
                        name="Fernando de Lima Marra",
                        email="joao@example.com"
                    )
                )
            except ValueError as e:
                print(f"Erro: {e}")
            ```
        """
        logger.info(f"Criando novo contato: {contact_data.name}")

        # Validação: verificar se email já existe (se fornecido)
        if contact_data.email:
            if ContactRepository.exists_by_email(db, contact_data.email):
                logger.warning(f"Tentativa de criar contato com email duplicado: {contact_data.email}")
                raise ValueError(f"Email {contact_data.email} já está cadastrado")

        # Criar contato
        contact = ContactRepository.create(db, contact_data)
        logger.info(f"Contato criado com sucesso - ID: {contact.sys_id}")

        return contact

    @staticmethod
    def get_all_contacts(
        db: Session,
        skip: int = 0,
        limit: int = 100,
        order_by: str = "created_at",
        order_desc: bool = True,
    ) -> tuple[List[Contact], int]:
        """
        Busca todos os contatos com paginação.

        Args:
            db: Sessão SQLAlchemy ativa
            skip: Número de registros a pular
            limit: Número máximo de registros
            order_by: Campo para ordenação
            order_desc: Ordenação descendente

        Returns:
            tuple[List[Contact], int]: Lista de contatos e total de registros

        Example:
            ```python
            contacts, total = ContactService.get_all_contacts(
                db=db,
                skip=0,
                limit=50
            )
            print(f"Encontrados {len(contacts)} de {total} contatos")
            ```
        """
        logger.debug(f"Buscando contatos - skip: {skip}, limit: {limit}")

        contacts = ContactRepository.get_all(
            db=db,
            skip=skip,
            limit=limit,
            order_by=order_by,
            order_desc=order_desc,
        )
        total = ContactRepository.count_all(db)

        logger.info(f"Encontrados {len(contacts)} contatos de {total} total")
        return contacts, total

    @staticmethod
    def get_contact_by_id(db: Session, sys_id: UUID) -> Optional[Contact]:
        """
        Busca um contato por ID.

        Args:
            db: Sessão SQLAlchemy ativa
            sys_id: UUID do contato

        Returns:
            Optional[Contact]: Contato encontrado ou None

        Example:
            ```python
            contact = ContactService.get_contact_by_id(db=db, sys_id=contact_id)
            if not contact:
                raise HTTPException(status_code=404, detail="Contato não encontrado")
            ```
        """
        logger.debug(f"Buscando contato por ID: {sys_id}")

        contact = ContactRepository.get_by_id(db, sys_id)

        if contact:
            logger.info(f"Contato encontrado: {contact.name}")
        else:
            logger.warning(f"Contato não encontrado - ID: {sys_id}")

        return contact

    @staticmethod
    def search_contacts_by_name(db: Session, name_query: str, limit: int = 50) -> List[Contact]:
        """
        Busca contatos por nome.

        Args:
            db: Sessão SQLAlchemy ativa
            name_query: Texto a buscar no nome
            limit: Número máximo de resultados

        Returns:
            List[Contact]: Lista de contatos encontrados

        Example:
            ```python
            contacts = ContactService.search_contacts_by_name(
                db=db,
                name_query="Silva"
            )
            ```
        """
        logger.info(f"Buscando contatos por nome: '{name_query}'")

        contacts = ContactRepository.search_by_name(db, name_query, limit)

        logger.info(f"Encontrados {len(contacts)} contatos com nome contendo '{name_query}'")
        return contacts

    @staticmethod
    def update_contact(db: Session, sys_id: UUID, contact_data: ContactUpdate) -> Optional[Contact]:
        """
        Atualiza um contato existente com validações.

        Valida se o novo email (se fornecido) já não está em uso
        por outro contato.

        Args:
            db: Sessão SQLAlchemy ativa
            sys_id: UUID do contato a atualizar
            contact_data: Dados de atualização

        Returns:
            Optional[Contact]: Contato atualizado ou None se não encontrado

        Raises:
            ValueError: Se o email já estiver em uso por outro contato

        Example:
            ```python
            try:
                contact = ContactService.update_contact(
                    db=db,
                    sys_id=contact_id,
                    contact_data=ContactUpdate(email="novo@example.com")
                )
            except ValueError as e:
                print(f"Erro: {e}")
            ```
        """
        logger.info(f"Atualizando contato: {sys_id}")

        # Verificar se contato existe
        existing_contact = ContactRepository.get_by_id(db, sys_id)
        if not existing_contact:
            logger.warning(f"Tentativa de atualizar contato inexistente - ID: {sys_id}")
            return None

        # Validação: verificar se novo email já existe (se fornecido)
        if contact_data.email:
            if ContactRepository.exists_by_email(db, contact_data.email, exclude_id=sys_id):
                logger.warning(
                    f"Tentativa de atualizar com email duplicado: {contact_data.email}"
                )
                raise ValueError(f"Email {contact_data.email} já está cadastrado para outro contato")

        # Atualizar contato
        updated_contact = ContactRepository.update(db, sys_id, contact_data)

        if updated_contact:
            logger.info(f"Contato atualizado com sucesso - ID: {sys_id}")

        return updated_contact

    @staticmethod
    def delete_contact(db: Session, sys_id: UUID) -> bool:
        """
        Exclui um contato do sistema.

        Args:
            db: Sessão SQLAlchemy ativa
            sys_id: UUID do contato a excluir

        Returns:
            bool: True se o contato foi excluído, False se não encontrado

        Example:
            ```python
            if ContactService.delete_contact(db=db, sys_id=contact_id):
                print("Contato excluído com sucesso")
            else:
                raise HTTPException(status_code=404, detail="Contato não encontrado")
            ```
        """
        logger.info(f"Excluindo contato: {sys_id}")

        # Verificar se contato existe antes de tentar excluir
        existing_contact = ContactRepository.get_by_id(db, sys_id)
        if not existing_contact:
            logger.warning(f"Tentativa de excluir contato inexistente - ID: {sys_id}")
            return False

        # Excluir contato
        was_deleted = ContactRepository.delete(db, sys_id)

        if was_deleted:
            logger.info(f"Contato excluído com sucesso - ID: {sys_id}")
        else:
            logger.error(f"Falha ao excluir contato - ID: {sys_id}")

        return was_deleted

    @staticmethod
    def validate_contact_exists(db: Session, sys_id: UUID) -> bool:
        """
        Valida se um contato existe no sistema.

        Args:
            db: Sessão SQLAlchemy ativa
            sys_id: UUID do contato

        Returns:
            bool: True se o contato existe, False caso contrário

        Example:
            ```python
            if not ContactService.validate_contact_exists(db=db, sys_id=contact_id):
                raise HTTPException(status_code=404, detail="Contato não encontrado")
            ```
        """
        return ContactRepository.exists_by_id(db, sys_id)

    @staticmethod
    def get_contacts_statistics(db: Session) -> dict:
        """
        Retorna estatísticas sobre os contatos.

        Preparado para expansão futura com métricas mais complexas.

        Args:
            db: Sessão SQLAlchemy ativa

        Returns:
            dict: Estatísticas dos contatos

        Example:
            ```python
            stats = ContactService.get_contacts_statistics(db=db)
            print(f"Total de contatos: {stats['total_contacts']}")
            ```
        """
        total = ContactRepository.count_all(db)
        contacts = ContactRepository.get_all(db, limit=total)

        contacts_with_email = sum(1 for c in contacts if c.has_email)
        contacts_with_phone = sum(1 for c in contacts if c.has_phone)

        return {
            "total_contacts": total,
            "contacts_with_email": contacts_with_email,
            "contacts_with_phone": contacts_with_phone,
            "contacts_with_both": sum(1 for c in contacts if c.has_email and c.has_phone),
        }
