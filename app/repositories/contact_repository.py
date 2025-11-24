"""
Repository layer para operações de banco de dados de Contact.

Implementa o padrão Repository para abstrair a lógica de acesso a dados,
facilitando testes e manutenção do código.
"""

from typing import List, Optional
from uuid import UUID

from sqlalchemy.orm import Session

from app.models.contact_model import Contact
from app.schemas.contact_schema import ContactCreate, ContactUpdate


class ContactRepository:
    """
    Repository para operações CRUD de Contact.

    Encapsula toda a lógica de acesso ao banco de dados,
    mantendo a camada de serviço limpa e testável.
    """

    @staticmethod
    def create(db: Session, contact_data: ContactCreate) -> Contact:
        """
        Cria um novo contato no banco de dados.

        Args:
            db: Sessão SQLAlchemy ativa
            contact_data: Dados do contato a ser criado

        Returns:
            Contact: Instância do contato criado com sys_id gerado

        Example:
            ```python
            new_contact = ContactRepository.create(
                db=db,
                contact_data=ContactCreate(
                    name="Fernando de Lima Marra",
                    email="joao@example.com"
                )
            )
            ```
        """
        db_contact = Contact(
            name=contact_data.name,
            phone=contact_data.phone,
            email=contact_data.email,
        )
        db.add(db_contact)
        db.commit()
        db.refresh(db_contact)
        return db_contact

    @staticmethod
    def get_all(
        db: Session,
        skip: int = 0,
        limit: int = 100,
        order_by: str = "created_at",
        order_desc: bool = True,
    ) -> List[Contact]:
        """
        Busca todos os contatos com suporte a paginação e ordenação.

        Args:
            db: Sessão SQLAlchemy ativa
            skip: Número de registros a pular (offset)
            limit: Número máximo de registros a retornar
            order_by: Campo para ordenação (created_at, name, email)
            order_desc: Se True, ordena em ordem decrescente

        Returns:
            List[Contact]: Lista de contatos encontrados

        Example:
            ```python
            # Buscar os 50 contatos mais recentes
            contacts = ContactRepository.get_all(
                db=db,
                skip=0,
                limit=50,
                order_by="created_at",
                order_desc=True
            )
            ```
        """
        query = db.query(Contact)

        # Aplicar ordenação
        order_column = getattr(Contact, order_by, Contact.created_at)
        if order_desc:
            query = query.order_by(order_column.desc())
        else:
            query = query.order_by(order_column.asc())

        # Aplicar paginação
        return query.offset(skip).limit(limit).all()

    @staticmethod
    def get_by_id(db: Session, sys_id: UUID) -> Optional[Contact]:
        """
        Busca um contato por sys_id.

        Args:
            db: Sessão SQLAlchemy ativa
            sys_id: UUID do contato

        Returns:
            Optional[Contact]: Instância do contato encontrado ou None

        Example:
            ```python
            from uuid import UUID

            contact_id = UUID("550e8400-e29b-41d4-a716-446655440000")
            contact = ContactRepository.get_by_id(db=db, sys_id=contact_id)
            if contact:
                print(f"Contato encontrado: {contact.name}")
            ```
        """
        return db.query(Contact).filter(Contact.sys_id == sys_id).first()

    @staticmethod
    def get_by_email(db: Session, email: str) -> Optional[Contact]:
        """
        Busca um contato por email.

        Args:
            db: Sessão SQLAlchemy ativa
            email: Email do contato

        Returns:
            Optional[Contact]: Instância do contato encontrado ou None

        Example:
            ```python
            contact = ContactRepository.get_by_email(
                db=db,
                email="joao@example.com"
            )
            ```
        """
        return db.query(Contact).filter(Contact.email == email).first()

    @staticmethod
    def search_by_name(db: Session, name_query: str, limit: int = 50) -> List[Contact]:
        """
        Busca contatos por nome (case-insensitive, busca parcial).

        Args:
            db: Sessão SQLAlchemy ativa
            name_query: Texto a buscar no nome
            limit: Número máximo de resultados

        Returns:
            List[Contact]: Lista de contatos encontrados

        Example:
            ```python
            # Buscar todos os contatos com "Silva" no nome
            contacts = ContactRepository.search_by_name(
                db=db,
                name_query="Silva"
            )
            ```
        """
        search_pattern = f"%{name_query}%"
        return (
            db.query(Contact)
            .filter(Contact.name.ilike(search_pattern))
            .limit(limit)
            .all()
        )

    @staticmethod
    def count_all(db: Session) -> int:
        """
        Retorna o total de contatos no banco de dados.

        Args:
            db: Sessão SQLAlchemy ativa

        Returns:
            int: Número total de contatos

        Example:
            ```python
            total = ContactRepository.count_all(db=db)
            print(f"Total de contatos: {total}")
            ```
        """
        return db.query(Contact).count()

    @staticmethod
    def update(db: Session, sys_id: UUID, contact_data: ContactUpdate) -> Optional[Contact]:
        """
        Atualiza um contato existente.

        Apenas os campos fornecidos são atualizados (atualização parcial).
        Campos não fornecidos mantêm seus valores originais.

        Args:
            db: Sessão SQLAlchemy ativa
            sys_id: UUID do contato a atualizar
            contact_data: Dados de atualização (campos opcionais)

        Returns:
            Optional[Contact]: Contato atualizado ou None se não encontrado

        Example:
            ```python
            updated_contact = ContactRepository.update(
                db=db,
                sys_id=contact_id,
                contact_data=ContactUpdate(email="novo@example.com")
            )
            ```
        """
        db_contact = ContactRepository.get_by_id(db, sys_id)
        if not db_contact:
            return None

        # Atualizar apenas campos fornecidos
        update_data = contact_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_contact, field, value)

        db.commit()
        db.refresh(db_contact)
        return db_contact

    @staticmethod
    def delete(db: Session, sys_id: UUID) -> bool:
        """
        Exclui um contato do banco de dados.

        Args:
            db: Sessão SQLAlchemy ativa
            sys_id: UUID do contato a excluir

        Returns:
            bool: True se o contato foi excluído, False se não encontrado

        Example:
            ```python
            was_deleted = ContactRepository.delete(db=db, sys_id=contact_id)
            if was_deleted:
                print("Contato excluído com sucesso")
            else:
                print("Contato não encontrado")
            ```
        """
        db_contact = ContactRepository.get_by_id(db, sys_id)
        if not db_contact:
            return False

        db.delete(db_contact)
        db.commit()
        return True

    @staticmethod
    def exists_by_id(db: Session, sys_id: UUID) -> bool:
        """
        Verifica se existe um contato com o sys_id fornecido.

        Args:
            db: Sessão SQLAlchemy ativa
            sys_id: UUID do contato

        Returns:
            bool: True se o contato existe, False caso contrário

        Example:
            ```python
            if ContactRepository.exists_by_id(db=db, sys_id=contact_id):
                print("Contato existe")
            ```
        """
        return db.query(Contact).filter(Contact.sys_id == sys_id).count() > 0

    @staticmethod
    def exists_by_email(db: Session, email: str, exclude_id: Optional[UUID] = None) -> bool:
        """
        Verifica se existe um contato com o email fornecido.

        Útil para validar unicidade de email.

        Args:
            db: Sessão SQLAlchemy ativa
            email: Email a verificar
            exclude_id: UUID opcional para excluir da verificação (útil em updates)

        Returns:
            bool: True se o email já existe, False caso contrário

        Example:
            ```python
            # Verificar se email já existe (novo contato)
            if ContactRepository.exists_by_email(db=db, email="novo@example.com"):
                raise ValueError("Email já cadastrado")

            # Verificar se email já existe (ignorando o próprio contato)
            if ContactRepository.exists_by_email(
                db=db,
                email="novo@example.com",
                exclude_id=current_contact_id
            ):
                raise ValueError("Email já cadastrado para outro contato")
            ```
        """
        query = db.query(Contact).filter(Contact.email == email)
        if exclude_id:
            query = query.filter(Contact.sys_id != exclude_id)
        return query.count() > 0
