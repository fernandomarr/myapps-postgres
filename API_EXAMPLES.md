# Exemplos de Uso da API - Alpha Contacts

Exemplos práticos de como usar a API do microsserviço alpha-contacts.

## Índice

- [Health Check](#health-check)
- [Criar Contato](#criar-contato)
- [Listar Contatos](#listar-contatos)
- [Buscar Contatos](#buscar-contatos)
- [Obter Contato por ID](#obter-contato-por-id)
- [Atualizar Contato](#atualizar-contato)
- [Excluir Contato](#excluir-contato)
- [Estatísticas](#estatísticas)

---

## Health Check

### Endpoint Raiz

```bash
curl http://localhost:8000/
```

**Resposta:**
```json
{
  "service": "alpha-contacts",
  "version": "1.0.0",
  "status": "online",
  "environment": "development",
  "docs": "/docs"
}
```

### Health Check Detalhado

```bash
curl http://localhost:8000/health
```

**Resposta:**
```json
{
  "service": "alpha-contacts",
  "version": "1.0.0",
  "status": "online",
  "environment": "development",
  "database": "healthy",
  "api_docs": "/docs"
}
```

---

## Criar Contato

### Contato Completo

```bash
curl -X POST http://localhost:8000/api/v1/contacts \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Fernando de Lima Marra",
    "phone": "+55 11 95250-8823",
    "email": "fernando.marra@livelo.com.br"
  }'
```

**Resposta (201 Created):**
```json
{
  "sys_id": "550e8400-e29b-41d4-a716-446655440000",
  "name": "Fernando de Lima Marra",
  "phone": "+55 11 95250-8823",
  "email": "fernando.marra@livelo.com.br",
  "created_at": "2024-01-15T10:30:00",
  "updated_at": "2024-01-15T10:30:00"
}
```

### Contato Mínimo (apenas nome)

```bash
curl -X POST http://localhost:8000/api/v1/contacts \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Maria Santos"
  }'
```

### Com HTTPie (mais legível)

```bash
http POST localhost:8000/api/v1/contacts \
  name="Fernando de Lima Marra" \
  phone="+55 11 95250-8823" \
  email="fernando.marra@livelo.com.br"
```

### Erro: Email Duplicado

```bash
# Tentar criar contato com email já existente
curl -X POST http://localhost:8000/api/v1/contacts \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Outro Nome",
    "email": "fernando.marra@livelo.com.br"
  }'
```

**Resposta (400 Bad Request):**
```json
{
  "detail": "Email fernando.marra@livelo.com.br já está cadastrado"
}
```

---

## Listar Contatos

### Listar Todos

```bash
curl http://localhost:8000/api/v1/contacts
```

**Resposta:**
```json
{
  "total": 2,
  "contacts": [
    {
      "sys_id": "550e8400-e29b-41d4-a716-446655440000",
      "name": "Fernando de Lima Marra",
      "phone": "+55 11 95250-8823",
      "email": "fernando.marra@livelo.com.br",
      "created_at": "2024-01-15T10:30:00",
      "updated_at": "2024-01-15T10:30:00"
    },
    {
      "sys_id": "660e8400-e29b-41d4-a716-446655440001",
      "name": "Maria Santos",
      "phone": "+55 11 99876-5432",
      "email": "maria.santos@example.com",
      "created_at": "2024-01-16T14:20:00",
      "updated_at": "2024-01-16T14:20:00"
    }
  ]
}
```

### Com Paginação

```bash
# Primeira página (10 itens)
curl "http://localhost:8000/api/v1/contacts?skip=0&limit=10"

# Segunda página
curl "http://localhost:8000/api/v1/contacts?skip=10&limit=10"

# Terceira página
curl "http://localhost:8000/api/v1/contacts?skip=20&limit=10"
```

### Ordenação

```bash
# Ordenar por nome (ascendente)
curl "http://localhost:8000/api/v1/contacts?order_by=name&order_desc=false"

# Ordenar por data de criação (descendente - padrão)
curl "http://localhost:8000/api/v1/contacts?order_by=created_at&order_desc=true"

# Ordenar por email
curl "http://localhost:8000/api/v1/contacts?order_by=email&order_desc=false"
```

### Paginação + Ordenação

```bash
curl "http://localhost:8000/api/v1/contacts?skip=0&limit=20&order_by=name&order_desc=false"
```

---

## Buscar Contatos

### Buscar por Nome

```bash
# Buscar "Silva"
curl "http://localhost:8000/api/v1/contacts/search?q=Silva"

# Buscar "Maria"
curl "http://localhost:8000/api/v1/contacts/search?q=Maria"

# Busca case-insensitive
curl "http://localhost:8000/api/v1/contacts/search?q=silva"
```

**Resposta:**
```json
[
  {
    "sys_id": "550e8400-e29b-41d4-a716-446655440000",
    "name": "Fernando de Lima Marra",
    "phone": "+55 11 95250-8823",
    "email": "fernando.marra@livelo.com.br",
    "created_at": "2024-01-15T10:30:00",
    "updated_at": "2024-01-15T10:30:00"
  }
]
```

### Com Limite de Resultados

```bash
curl "http://localhost:8000/api/v1/contacts/search?q=Silva&limit=5"
```

---

## Obter Contato por ID

```bash
curl http://localhost:8000/api/v1/contacts/550e8400-e29b-41d4-a716-446655440000
```

**Resposta (200 OK):**
```json
{
  "sys_id": "550e8400-e29b-41d4-a716-446655440000",
  "name": "Fernando de Lima Marra",
  "phone": "+55 11 95250-8823",
  "email": "fernando.marra@livelo.com.br",
  "created_at": "2024-01-15T10:30:00",
  "updated_at": "2024-01-15T10:30:00"
}
```

### Contato Não Encontrado

```bash
curl http://localhost:8000/api/v1/contacts/999e8400-e29b-41d4-a716-999999999999
```

**Resposta (404 Not Found):**
```json
{
  "detail": "Contato não encontrado"
}
```

---

## Atualizar Contato

### Atualização Completa

```bash
curl -X PUT http://localhost:8000/api/v1/contacts/550e8400-e29b-41d4-a716-446655440000 \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Fernando de Lima Marra Atualizado",
    "phone": "+55 11 91234-5678",
    "email": "joao.novo@example.com"
  }'
```

### Atualização Parcial (apenas email)

```bash
curl -X PUT http://localhost:8000/api/v1/contacts/550e8400-e29b-41d4-a716-446655440000 \
  -H "Content-Type: application/json" \
  -d '{
    "email": "joao.novo@example.com"
  }'
```

### Atualização Parcial (apenas nome)

```bash
curl -X PUT http://localhost:8000/api/v1/contacts/550e8400-e29b-41d4-a716-446655440000 \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Fernando de Lima Marra Jr."
  }'
```

**Resposta (200 OK):**
```json
{
  "sys_id": "550e8400-e29b-41d4-a716-446655440000",
  "name": "Fernando de Lima Marra Jr.",
  "phone": "+55 11 95250-8823",
  "email": "fernando.marra@livelo.com.br",
  "created_at": "2024-01-15T10:30:00",
  "updated_at": "2024-01-15T15:45:00"
}
```

### Com HTTPie

```bash
http PUT localhost:8000/api/v1/contacts/550e8400-e29b-41d4-a716-446655440000 \
  name="Fernando de Lima Marra Atualizado"
```

---

## Excluir Contato

```bash
curl -X DELETE http://localhost:8000/api/v1/contacts/550e8400-e29b-41d4-a716-446655440000
```

**Resposta (200 OK):**
```json
{
  "message": "Contato excluído com sucesso",
  "detail": "O contato 550e8400-e29b-41d4-a716-446655440000 foi removido permanentemente do sistema"
}
```

### Tentar Excluir Contato Inexistente

```bash
curl -X DELETE http://localhost:8000/api/v1/contacts/999e8400-e29b-41d4-a716-999999999999
```

**Resposta (404 Not Found):**
```json
{
  "detail": "Contato não encontrado"
}
```

---

## Estatísticas

```bash
curl http://localhost:8000/api/v1/contacts/statistics
```

**Resposta:**
```json
{
  "total_contacts": 10,
  "contacts_with_email": 8,
  "contacts_with_phone": 7,
  "contacts_with_both": 6
}
```

---

## Usando JavaScript (Fetch API)

### Criar Contato

```javascript
const createContact = async () => {
  const response = await fetch('http://localhost:8000/api/v1/contacts', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      name: 'Fernando de Lima Marra',
      phone: '+55 11 95250-8823',
      email: 'fernando.marra@livelo.com.br'
    })
  });

  const data = await response.json();
  console.log(data);
};
```

### Listar Contatos

```javascript
const listContacts = async () => {
  const response = await fetch('http://localhost:8000/api/v1/contacts');
  const data = await response.json();
  console.log(data.contacts);
};
```

### Atualizar Contato

```javascript
const updateContact = async (contactId) => {
  const response = await fetch(`http://localhost:8000/api/v1/contacts/${contactId}`, {
    method: 'PUT',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      email: 'novo.email@example.com'
    })
  });

  const data = await response.json();
  console.log(data);
};
```

---

## Usando Python (Requests)

### Criar Contato

```python
import requests

url = "http://localhost:8000/api/v1/contacts"
data = {
    "name": "Fernando de Lima Marra",
    "phone": "+55 11 95250-8823",
    "email": "fernando.marra@livelo.com.br"
}

response = requests.post(url, json=data)
print(response.json())
```

### Listar Contatos

```python
import requests

url = "http://localhost:8000/api/v1/contacts"
params = {"skip": 0, "limit": 10}

response = requests.get(url, params=params)
contacts = response.json()["contacts"]
for contact in contacts:
    print(f"{contact['name']} - {contact['email']}")
```

---

## Coleção Postman

Importe a coleção Postman para testar facilmente:

```json
{
  "info": {
    "name": "Alpha Contacts API",
    "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"
  },
  "item": [
    {
      "name": "Create Contact",
      "request": {
        "method": "POST",
        "header": [{"key": "Content-Type", "value": "application/json"}],
        "body": {
          "mode": "raw",
          "raw": "{\"name\": \"Fernando de Lima Marra\", \"email\": \"joao@example.com\"}"
        },
        "url": {"raw": "http://localhost:8000/api/v1/contacts"}
      }
    }
  ]
}
```

---

## Dicas

1. Use a documentação interativa em `http://localhost:8000/docs`
2. Todos os endpoints retornam JSON
3. UUIDs devem estar no formato correto
4. Emails são validados automaticamente
5. Campos opcionais podem ser omitidos

---

**Para mais exemplos, acesse a documentação Swagger em `/docs`**
