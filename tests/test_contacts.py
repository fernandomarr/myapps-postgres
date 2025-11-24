"""
Testes unitários para endpoints de Contact.

Testa todos os endpoints da API de contatos, incluindo
casos de sucesso e cenários de erro.
"""

import pytest
from fastapi.testclient import TestClient


class TestCreateContact:
    """Testes para criação de contatos."""

    def test_create_contact_full_data(self, client: TestClient, sample_contact_data: dict):
        """Testa criação de contato com todos os dados."""
        response = client.post("/api/v1/contacts", json=sample_contact_data)

        assert response.status_code == 201
        data = response.json()
        assert data["name"] == sample_contact_data["name"]
        assert data["phone"] == sample_contact_data["phone"]
        assert data["email"] == sample_contact_data["email"]
        assert "sys_id" in data
        assert "created_at" in data
        assert "updated_at" in data

    def test_create_contact_minimal_data(
        self, client: TestClient, sample_contact_data_minimal: dict
    ):
        """Testa criação de contato apenas com nome (campo obrigatório)."""
        response = client.post("/api/v1/contacts", json=sample_contact_data_minimal)

        assert response.status_code == 201
        data = response.json()
        assert data["name"] == sample_contact_data_minimal["name"]
        assert data["phone"] is None
        assert data["email"] is None

    def test_create_contact_without_name(self, client: TestClient):
        """Testa que criar contato sem nome retorna erro 422."""
        response = client.post(
            "/api/v1/contacts",
            json={"phone": "+55 11 95250-8823", "email": "test@example.com"},
        )

        assert response.status_code == 422

    def test_create_contact_invalid_email(self, client: TestClient):
        """Testa que criar contato com email inválido retorna erro 422."""
        response = client.post(
            "/api/v1/contacts",
            json={"name": "Test User", "email": "invalid-email"},
        )

        assert response.status_code == 422

    def test_create_contact_duplicate_email(self, client: TestClient):
        """Testa que criar contato com email duplicado retorna erro 400."""
        contact_data = {
            "name": "User One",
            "email": "duplicate@example.com",
        }

        # Criar primeiro contato
        response1 = client.post("/api/v1/contacts", json=contact_data)
        assert response1.status_code == 201

        # Tentar criar segundo contato com mesmo email
        contact_data["name"] = "User Two"
        response2 = client.post("/api/v1/contacts", json=contact_data)
        assert response2.status_code == 400
        assert "já está cadastrado" in response2.json()["detail"]

    def test_create_contact_empty_name(self, client: TestClient):
        """Testa que criar contato com nome vazio retorna erro."""
        response = client.post("/api/v1/contacts", json={"name": "   "})

        assert response.status_code == 422


class TestGetContacts:
    """Testes para listagem de contatos."""

    def test_get_empty_contacts_list(self, client: TestClient):
        """Testa listagem quando não há contatos."""
        response = client.get("/api/v1/contacts")

        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 0
        assert data["contacts"] == []

    def test_get_contacts_list(self, client: TestClient, multiple_contacts):
        """Testa listagem de contatos."""
        response = client.get("/api/v1/contacts")

        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 5
        assert len(data["contacts"]) == 5

    def test_get_contacts_with_pagination(self, client: TestClient, multiple_contacts):
        """Testa paginação na listagem de contatos."""
        # Primeira página
        response1 = client.get("/api/v1/contacts?skip=0&limit=2")
        assert response1.status_code == 200
        data1 = response1.json()
        assert len(data1["contacts"]) == 2
        assert data1["total"] == 5

        # Segunda página
        response2 = client.get("/api/v1/contacts?skip=2&limit=2")
        assert response2.status_code == 200
        data2 = response2.json()
        assert len(data2["contacts"]) == 2

        # Terceira página
        response3 = client.get("/api/v1/contacts?skip=4&limit=2")
        assert response3.status_code == 200
        data3 = response3.json()
        assert len(data3["contacts"]) == 1

    def test_get_contacts_ordering(self, client: TestClient, multiple_contacts):
        """Testa ordenação na listagem de contatos."""
        # Ordenar por nome ascendente
        response = client.get("/api/v1/contacts?order_by=name&order_desc=false")

        assert response.status_code == 200
        data = response.json()
        names = [c["name"] for c in data["contacts"]]
        assert names == sorted(names)


class TestGetContactById:
    """Testes para obter contato por ID."""

    def test_get_existing_contact(self, client: TestClient, create_contact):
        """Testa obter contato existente por ID."""
        contact = create_contact(name="Test User", email="test@example.com")

        response = client.get(f"/api/v1/contacts/{contact.sys_id}")

        assert response.status_code == 200
        data = response.json()
        assert data["sys_id"] == str(contact.sys_id)
        assert data["name"] == contact.name
        assert data["email"] == contact.email

    def test_get_nonexistent_contact(self, client: TestClient):
        """Testa obter contato que não existe retorna 404."""
        fake_uuid = "550e8400-e29b-41d4-a716-446655440000"
        response = client.get(f"/api/v1/contacts/{fake_uuid}")

        assert response.status_code == 404
        assert "não encontrado" in response.json()["detail"]

    def test_get_contact_invalid_uuid(self, client: TestClient):
        """Testa obter contato com UUID inválido retorna 422."""
        response = client.get("/api/v1/contacts/invalid-uuid")

        assert response.status_code == 422


class TestSearchContacts:
    """Testes para busca de contatos por nome."""

    def test_search_contacts_found(self, client: TestClient, multiple_contacts):
        """Testa busca de contatos que retorna resultados."""
        response = client.get("/api/v1/contacts/search?q=Silva")

        assert response.status_code == 200
        data = response.json()
        assert len(data) > 0
        assert any("Silva" in contact["name"] for contact in data)

    def test_search_contacts_not_found(self, client: TestClient, multiple_contacts):
        """Testa busca de contatos que não retorna resultados."""
        response = client.get("/api/v1/contacts/search?q=Inexistente")

        assert response.status_code == 200
        data = response.json()
        assert len(data) == 0

    def test_search_contacts_case_insensitive(self, client: TestClient, multiple_contacts):
        """Testa que busca é case-insensitive."""
        response = client.get("/api/v1/contacts/search?q=silva")

        assert response.status_code == 200
        data = response.json()
        assert len(data) > 0

    def test_search_contacts_without_query(self, client: TestClient):
        """Testa que busca sem query retorna erro 422."""
        response = client.get("/api/v1/contacts/search")

        assert response.status_code == 422


class TestUpdateContact:
    """Testes para atualização de contatos."""

    def test_update_contact_all_fields(self, client: TestClient, create_contact):
        """Testa atualização de todos os campos do contato."""
        contact = create_contact(name="Old Name", email="old@example.com")

        update_data = {
            "name": "New Name",
            "phone": "+55 11 91234-5678",
            "email": "new@example.com",
        }

        response = client.put(f"/api/v1/contacts/{contact.sys_id}", json=update_data)

        assert response.status_code == 200
        data = response.json()
        assert data["name"] == update_data["name"]
        assert data["phone"] == update_data["phone"]
        assert data["email"] == update_data["email"]

    def test_update_contact_partial(self, client: TestClient, create_contact):
        """Testa atualização parcial de contato."""
        contact = create_contact(
            name="Original Name", email="original@example.com", phone="+55 11 91111-1111"
        )

        update_data = {"name": "Updated Name"}

        response = client.put(f"/api/v1/contacts/{contact.sys_id}", json=update_data)

        assert response.status_code == 200
        data = response.json()
        assert data["name"] == update_data["name"]
        # Campos não atualizados devem permanecer iguais
        assert data["email"] == contact.email
        assert data["phone"] == contact.phone

    def test_update_nonexistent_contact(self, client: TestClient):
        """Testa atualizar contato que não existe retorna 404."""
        fake_uuid = "550e8400-e29b-41d4-a716-446655440000"
        response = client.put(f"/api/v1/contacts/{fake_uuid}", json={"name": "Test"})

        assert response.status_code == 404

    def test_update_contact_duplicate_email(self, client: TestClient, create_contact):
        """Testa que atualizar com email duplicado retorna erro 400."""
        contact1 = create_contact(name="User 1", email="user1@example.com")
        contact2 = create_contact(name="User 2", email="user2@example.com")

        # Tentar atualizar contact2 com email de contact1
        response = client.put(
            f"/api/v1/contacts/{contact2.sys_id}", json={"email": "user1@example.com"}
        )

        assert response.status_code == 400
        assert "já está cadastrado" in response.json()["detail"]

    def test_update_contact_invalid_email(self, client: TestClient, create_contact):
        """Testa atualizar com email inválido retorna erro 422."""
        contact = create_contact(name="Test User")

        response = client.put(
            f"/api/v1/contacts/{contact.sys_id}", json={"email": "invalid-email"}
        )

        assert response.status_code == 422


class TestDeleteContact:
    """Testes para exclusão de contatos."""

    def test_delete_existing_contact(self, client: TestClient, create_contact):
        """Testa exclusão de contato existente."""
        contact = create_contact(name="To Delete")

        response = client.delete(f"/api/v1/contacts/{contact.sys_id}")

        assert response.status_code == 200
        assert "excluído com sucesso" in response.json()["message"]

        # Verificar que contato foi realmente excluído
        get_response = client.get(f"/api/v1/contacts/{contact.sys_id}")
        assert get_response.status_code == 404

    def test_delete_nonexistent_contact(self, client: TestClient):
        """Testa excluir contato que não existe retorna 404."""
        fake_uuid = "550e8400-e29b-41d4-a716-446655440000"
        response = client.delete(f"/api/v1/contacts/{fake_uuid}")

        assert response.status_code == 404


class TestStatistics:
    """Testes para estatísticas de contatos."""

    def test_get_statistics_empty(self, client: TestClient):
        """Testa estatísticas quando não há contatos."""
        response = client.get("/api/v1/contacts/statistics")

        assert response.status_code == 200
        data = response.json()
        assert data["total_contacts"] == 0

    def test_get_statistics_with_contacts(self, client: TestClient, multiple_contacts):
        """Testa estatísticas com contatos cadastrados."""
        response = client.get("/api/v1/contacts/statistics")

        assert response.status_code == 200
        data = response.json()
        assert data["total_contacts"] == 5
        assert "contacts_with_email" in data
        assert "contacts_with_phone" in data
        assert "contacts_with_both" in data


class TestHealthEndpoints:
    """Testes para endpoints de health check."""

    def test_root_endpoint(self, client: TestClient):
        """Testa endpoint raiz."""
        response = client.get("/")

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "online"
        assert "version" in data

    def test_health_endpoint(self, client: TestClient):
        """Testa endpoint de health check."""
        response = client.get("/health")

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "online"
        assert "database" in data
