# Alpha Contacts - Microsserviço de Gerenciamento de Contatos

![Python](https://img.shields.io/badge/python-3.11+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.109+-green.svg)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-blue.svg)
![License](https://img.shields.io/badge/license-MIT-blue.svg)

Microsserviço RESTful para gerenciamento de contatos desenvolvido com **Clean Architecture**, seguindo boas práticas de desenvolvimento e padrões de mercado.

## Índice

- [Visão Geral](#visão-geral)
- [Arquitetura](#arquitetura)
- [Tecnologias](#tecnologias)
- [Requisitos](#requisitos)
- [Instalação](#instalação)
- [Configuração](#configuração)
- [Execução](#execução)
- [Migrações de Banco de Dados](#migrações-de-banco-de-dados)
- [Testes](#testes)
- [Documentação da API](#documentação-da-api)
- [Estrutura do Projeto](#estrutura-do-projeto)
- [Docker](#docker)
- [Comandos Úteis](#comandos-úteis)
- [Expansão Futura](#expansão-futura)
- [Contribuição](#contribuição)

---

## Visão Geral

O **alpha-contacts** é um microsserviço completo para gerenciamento de contatos que oferece:

- CRUD completo de contatos
- Busca avançada por nome
- Paginação e ordenação
- Estatísticas de contatos
- Validação robusta de dados
- API versionada (v1)
- Documentação OpenAPI/Swagger automática
- Testes unitários completos
- Containerização Docker
- Sistema de logs estruturado

### Funcionalidades

- Criar novos contatos
- Listar todos os contatos com paginação
- Buscar contatos por nome (case-insensitive)
- Obter contato específico por UUID
- Atualizar dados de contatos (suporta atualização parcial)
- Excluir contatos
- Obter estatísticas dos contatos
- Health check endpoints

---

## Arquitetura

O projeto segue **Clean Architecture / Domain-Driven Design** com separação clara de responsabilidades:

```
┌─────────────────────────────────────────────────────────────┐
│                      API Layer (FastAPI)                     │
│                     Controllers / Routes                     │
└──────────────────────────┬──────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────┐
│                      Service Layer                           │
│              Business Logic / Validations                    │
└──────────────────────────┬──────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────┐
│                    Repository Layer                          │
│                  Data Access / ORM                           │
└──────────────────────────┬──────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────┐
│                    Database (PostgreSQL)                     │
│                   tbl_alpha_contacts                         │
└─────────────────────────────────────────────────────────────┘
```

### Camadas

- **Controllers**: Recebem requisições HTTP, validam entrada e retornam respostas
- **Services**: Contêm lógica de negócio e orquestram operações
- **Repositories**: Abstraem acesso ao banco de dados
- **Models**: Definem estrutura de dados (ORM)
- **Schemas**: Validam e serializam dados (Pydantic)

---

## Tecnologias

### Backend

- **Python 3.11+** - Linguagem de programação
- **FastAPI** - Framework web moderno e rápido
- **Pydantic** - Validação de dados
- **SQLAlchemy** - ORM para banco de dados
- **Alembic** - Gerenciamento de migrações
- **PostgreSQL** - Banco de dados relacional
- **Loguru** - Sistema de logs estruturado

### Gerenciamento

- **Poetry** - Gerenciador de dependências
- **Docker** - Containerização
- **Docker Compose** - Orquestração de containers

### Testes

- **Pytest** - Framework de testes
- **HTTPX** - Cliente HTTP para testes
- **Factory Boy** - Geração de fixtures

### Qualidade de Código

- **Black** - Formatação de código
- **isort** - Ordenação de imports
- **MyPy** - Verificação de tipos
- **Flake8** - Linting

---

## Requisitos

### Desenvolvimento Local

- Python 3.11 ou superior
- PostgreSQL 16 ou superior
- Poetry 1.7+

### Docker (Recomendado)

- Docker 24+
- Docker Compose 2.0+

---

## Instalação

### 1. Clonar o repositório

```bash
git clone <repository-url>
cd alpha-contacts
```

### 2. Instalar Poetry

```bash
# Linux/macOS
curl -sSL https://install.python-poetry.org | python3 -

# Windows (PowerShell)
(Invoke-WebRequest -Uri https://install.python-poetry.org -UseBasicParsing).Content | python -
```

### 3. Instalar dependências

```bash
poetry install
```

---

## Configuração

### 1. Criar arquivo de ambiente

```bash
cp .env.example .env
```

### 2. Configurar variáveis de ambiente

Edite o arquivo `.env` com suas configurações:

```bash
# Banco de dados local
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/alpha_contacts

# Banco de dados Docker
# DATABASE_URL=postgresql://postgres:postgres@postgres:5432/alpha_contacts

# Ambiente
APP_ENV=development
DEBUG=true
LOG_LEVEL=INFO
```

### 3. Criar banco de dados

```bash
# PostgreSQL local
createdb alpha_contacts

# Ou via Docker (veja seção Docker)
```

---

## Execução

### Opção 1: Execução Local

```bash
# Ativar ambiente virtual
poetry shell

# Aplicar migrações
poetry run alembic upgrade head

# Iniciar servidor de desenvolvimento
poetry run uvicorn main:app --reload

# Ou usando Python diretamente
poetry run python main.py
```

A aplicação estará disponível em: `http://localhost:8000`

### Opção 2: Docker Compose (Recomendado)

```bash
# Iniciar todos os serviços
docker-compose up -d

# Ver logs
docker-compose logs -f api

# Parar serviços
docker-compose down
```

---

## Migrações de Banco de Dados

O projeto usa **Alembic** para gerenciar migrações de banco de dados.

### Aplicar migrações

```bash
# Aplicar todas as migrações pendentes
poetry run alembic upgrade head

# Aplicar migração específica
poetry run alembic upgrade <revision>
```

### Criar nova migração

```bash
# Auto-gerar migração baseada nas mudanças dos models
poetry run alembic revision --autogenerate -m "Descrição da mudança"

# Criar migração vazia
poetry run alembic revision -m "Descrição da mudança"
```

### Reverter migração

```bash
# Reverter última migração
poetry run alembic downgrade -1

# Reverter para migração específica
poetry run alembic downgrade <revision>

# Reverter todas as migrações
poetry run alembic downgrade base
```

### Ver histórico de migrações

```bash
# Ver histórico
poetry run alembic history

# Ver migração atual
poetry run alembic current

# Ver próximas migrações
poetry run alembic heads
```

---

## Testes

### Executar todos os testes

```bash
poetry run pytest
```

### Executar com cobertura

```bash
poetry run pytest --cov=app --cov-report=html
```

### Executar testes específicos

```bash
# Testar arquivo específico
poetry run pytest tests/test_contacts.py

# Testar classe específica
poetry run pytest tests/test_contacts.py::TestCreateContact

# Testar método específico
poetry run pytest tests/test_contacts.py::TestCreateContact::test_create_contact_full_data
```

### Ver relatório de cobertura

```bash
# Abrir relatório HTML
open htmlcov/index.html  # macOS
xdg-open htmlcov/index.html  # Linux
start htmlcov/index.html  # Windows
```

---

## Documentação da API

A documentação interativa da API está disponível automaticamente:

- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`
- **OpenAPI JSON**: `http://localhost:8000/openapi.json`

### Endpoints Principais

#### Health Check

```http
GET /
GET /health
```

#### Contatos

```http
POST   /api/v1/contacts              # Criar contato
GET    /api/v1/contacts              # Listar contatos (paginado)
GET    /api/v1/contacts/search?q=nome # Buscar por nome
GET    /api/v1/contacts/statistics   # Estatísticas
GET    /api/v1/contacts/{sys_id}     # Obter por ID
PUT    /api/v1/contacts/{sys_id}     # Atualizar contato
DELETE /api/v1/contacts/{sys_id}     # Excluir contato
```

### Exemplos de Requisições

#### Criar Contato

```bash
curl -X POST "http://localhost:8000/api/v1/contacts" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Fernando de Lima Marra",
    "phone": "+55 11 95250-8823",
    "email": "fernando.marra@livelo.com.br"
  }'
```

#### Listar Contatos

```bash
curl "http://localhost:8000/api/v1/contacts?skip=0&limit=10"
```

#### Buscar por Nome

```bash
curl "http://localhost:8000/api/v1/contacts/search?q=Silva&limit=50"
```

#### Atualizar Contato

```bash
curl -X PUT "http://localhost:8000/api/v1/contacts/{sys_id}" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "novo.email@example.com"
  }'
```

---

## Estrutura do Projeto

```
alpha-contacts/
│
├── app/                          # Código da aplicação
│   ├── api/                      # Camada de API
│   │   └── v1/                   # Versão 1 da API
│   │       ├── controllers/      # Controllers/Handlers HTTP
│   │       │   └── contacts_controller.py
│   │       └── routers.py        # Agregador de rotas
│   │
│   ├── core/                     # Configurações centrais
│   │   ├── config.py             # Configurações da aplicação
│   │   ├── database.py           # Configuração do banco
│   │   └── logging_config.py    # Configuração de logs
│   │
│   ├── models/                   # Modelos ORM
│   │   └── contact_model.py
│   │
│   ├── repositories/             # Camada de acesso a dados
│   │   └── contact_repository.py
│   │
│   ├── schemas/                  # Schemas Pydantic
│   │   └── contact_schema.py
│   │
│   └── services/                 # Lógica de negócio
│       └── contact_service.py
│
├── migrations/                   # Migrações Alembic
│   ├── versions/                 # Scripts de migração
│   ├── env.py                    # Configuração do Alembic
│   └── script.py.mako            # Template de migração
│
├── tests/                        # Testes unitários
│   ├── conftest.py               # Fixtures compartilhadas
│   └── test_contacts.py          # Testes de contatos
│
├── logs/                         # Arquivos de log (gerado)
│
├── .env.example                  # Exemplo de variáveis de ambiente
├── .gitignore                    # Arquivos ignorados pelo Git
├── alembic.ini                   # Configuração do Alembic
├── docker-compose.yml            # Orquestração Docker
├── Dockerfile                    # Imagem Docker
├── main.py                       # Ponto de entrada da aplicação
├── pyproject.toml                # Configuração Poetry
└── README.md                     # Este arquivo
```

---

## Docker

### Serviços Disponíveis

O `docker-compose.yml` fornece 3 serviços:

1. **postgres** - Banco de dados PostgreSQL 16
2. **api** - Aplicação FastAPI
3. **pgadmin** - Interface web para PostgreSQL (opcional)

### Comandos Docker

```bash
# Iniciar todos os serviços
docker-compose up -d

# Iniciar com pgAdmin (opcional)
docker-compose --profile tools up -d

# Ver logs
docker-compose logs -f
docker-compose logs -f api

# Parar serviços
docker-compose stop

# Parar e remover containers
docker-compose down

# Reconstruir imagens
docker-compose build
docker-compose up -d --build

# Limpar volumes (CUIDADO: remove dados)
docker-compose down -v
```

### Acessar serviços

- **API**: `http://localhost:8000`
- **Documentação**: `http://localhost:8000/docs`
- **PgAdmin**: `http://localhost:5050` (usuário: `admin@admin.com`, senha: `admin`)

### Executar comandos no container

```bash
# Entrar no container da API
docker-compose exec api bash

# Executar migração no container
docker-compose exec api alembic upgrade head

# Ver logs da aplicação
docker-compose exec api tail -f logs/alpha-contacts.log
```

---

## Comandos Úteis

### Poetry

```bash
# Adicionar nova dependência
poetry add <package>

# Adicionar dependência de desenvolvimento
poetry add --group dev <package>

# Atualizar dependências
poetry update

# Ver dependências instaladas
poetry show

# Exportar requirements.txt
poetry export -f requirements.txt --output requirements.txt
```

### Formatação de Código

```bash
# Formatar código com Black
poetry run black app/ tests/

# Ordenar imports
poetry run isort app/ tests/

# Verificar tipos com MyPy
poetry run mypy app/

# Lint com Flake8
poetry run flake8 app/ tests/
```

### Banco de Dados

```bash
# Conectar ao PostgreSQL
psql -U postgres -d alpha_contacts

# Backup do banco
pg_dump -U postgres alpha_contacts > backup.sql

# Restaurar backup
psql -U postgres alpha_contacts < backup.sql
```

---

## Expansão Futura

O projeto está preparado para as seguintes expansões:

### Funcionalidades

- [ ] Autenticação e autorização (JWT)
- [ ] Importação em massa de contatos (CSV, Excel)
- [ ] Exportação de dados (PDF, CSV, JSON)
- [ ] Upload de fotos de perfil
- [ ] Histórico de alterações (audit log)
- [ ] Soft delete (exclusão lógica)
- [ ] Tags e categorização de contatos
- [ ] Integração com serviços externos (CRM, email marketing)

### Infraestrutura

- [ ] Cache com Redis
- [ ] Fila de mensagens (RabbitMQ/Kafka)
- [ ] Elasticsearch para busca avançada
- [ ] Monitoramento com Prometheus + Grafana
- [ ] CI/CD com GitHub Actions
- [ ] Deploy em Kubernetes (Helm Charts)
- [ ] API Gateway (Kong/Nginx)

### Qualidade

- [ ] Testes de integração
- [ ] Testes de carga (Locust)
- [ ] Análise de segurança (Bandit)
- [ ] Documentação com MkDocs
- [ ] OpenTelemetry para observabilidade

---

## Modelo de Dados

### Tabela: tbl_alpha_contacts

| Campo       | Tipo      | Descrição                    | Restrições        |
| ----------- | --------- | ---------------------------- | ----------------- |
| sys_id      | UUID      | Identificador único          | PK, auto-gerado   |
| name        | VARCHAR   | Nome completo                | NOT NULL, indexed |
| phone       | VARCHAR   | Telefone                     | NULL              |
| email       | VARCHAR   | Email                        | NULL, indexed     |
| created_at  | TIMESTAMP | Data/hora de criação         | NOT NULL          |
| updated_at  | TIMESTAMP | Data/hora da última alteração | NOT NULL          |

---

## Tratamento de Erros

A API retorna códigos HTTP apropriados:

- **200 OK** - Requisição bem-sucedida
- **201 Created** - Recurso criado com sucesso
- **400 Bad Request** - Dados inválidos ou regra de negócio violada
- **404 Not Found** - Recurso não encontrado
- **422 Unprocessable Entity** - Erro de validação
- **500 Internal Server Error** - Erro interno do servidor

### Exemplo de Resposta de Erro

```json
{
  "detail": "Email joao@example.com já está cadastrado"
}
```

---

## Performance

### Otimizações Implementadas

- Pool de conexões do SQLAlchemy configurado
- Índices em campos frequentemente consultados (sys_id, name, email)
- Paginação obrigatória em listagens
- Queries otimizadas com eager loading quando necessário
- Docker multi-stage build para imagens menores
- Health checks automáticos

### Benchmarks Esperados

Com configuração padrão:

- Criar contato: ~50ms
- Listar 100 contatos: ~100ms
- Buscar por nome: ~80ms
- Atualizar contato: ~60ms

---

## Segurança

### Boas Práticas Implementadas

- Container Docker roda com usuário não-root
- Validação rigorosa de entrada com Pydantic
- Proteção contra SQL Injection (uso de ORM)
- CORS configurável
- Secrets não commitados (arquivo .env)
- Dependências atualizadas e sem vulnerabilidades conhecidas

### Recomendações para Produção

- Usar HTTPS (TLS/SSL)
- Implementar rate limiting
- Adicionar autenticação JWT
- Configurar firewalls adequadamente
- Usar secrets management (Vault, AWS Secrets Manager)
- Habilitar auditoria de acessos

---

## Troubleshooting

### Erro: "Database connection failed"

**Solução**: Verifique se o PostgreSQL está rodando e as credenciais no `.env` estão corretas.

```bash
# Testar conexão
psql -U postgres -h localhost -d alpha_contacts
```

### Erro: "Port 8000 already in use"

**Solução**: Mude a porta no `.env` ou pare o processo usando a porta 8000.

```bash
# Ver processo na porta 8000
lsof -i :8000

# Matar processo
kill -9 <PID>
```

### Erro ao instalar dependências no Docker

**Solução**: Reconstrua a imagem sem cache.

```bash
docker-compose build --no-cache
```

---

## Contribuição

Contribuições são bem-vindas! Por favor:

1. Faça um fork do projeto
2. Crie uma branch para sua feature (`git checkout -b feature/AmazingFeature`)
3. Commit suas mudanças (`git commit -m 'Add some AmazingFeature'`)
4. Push para a branch (`git push origin feature/AmazingFeature`)
5. Abra um Pull Request

### Padrões de Código

- Siga PEP 8
- Use type hints
- Escreva docstrings
- Adicione testes para novas funcionalidades
- Mantenha cobertura de testes acima de 80%

---

## Licença

Este projeto está sob a licença MIT. Veja o arquivo `LICENSE` para mais detalhes.

---

## Suporte

Para reportar bugs ou solicitar funcionalidades, abra uma issue no repositório.

---

## Autores

- **Alpha Team** - Desenvolvimento inicial

---

## Agradecimentos

- FastAPI pela excelente documentação
- Comunidade Python pelo ecossistema incrível
- Todos os contribuidores open-source

---

**Desenvolvido com ❤️ usando FastAPI e Clean Architecture**

PROJETO UTILIZADO PARA BANCO DE DADOS RELACIONAL
