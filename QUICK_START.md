# Quick Start - Alpha Contacts

Guia rápido para rodar o projeto em **menos de 5 minutos**.

## Opção 1: Docker (Mais Rápido) ⚡

```bash
# 1. Clone o repositório
git clone <repo-url>
cd alpha-contacts

# 2. Inicie tudo com Docker
docker-compose up -d

# 3. Acesse a documentação
open http://localhost:8000/docs
```

**Pronto!** A aplicação está rodando com banco de dados e tudo configurado.

---

## Opção 2: Desenvolvimento Local 💻

### Pré-requisitos

- Python 3.11+
- PostgreSQL 16+
- Poetry

### Passos

```bash
# 1. Clone o repositório
git clone <repo-url>
cd alpha-contacts

# 2. Execute o script de inicialização
./scripts/init.sh

# 3. Configure o .env
cp .env.example .env
# Edite .env com suas configurações

# 4. Inicie o PostgreSQL
# Via Docker:
docker-compose up -d postgres

# Ou local:
# createdb alpha_contacts

# 5. Aplique as migrações
poetry run alembic upgrade head

# 6. Inicie a aplicação
poetry run uvicorn main:app --reload
```

---

## Testes Rápidos 🧪

```bash
# Executar testes
poetry run pytest

# Com cobertura
poetry run pytest --cov=app
```

---

## Comandos Úteis

### Usando Make

```bash
make help           # Ver todos os comandos
make install        # Instalar dependências
make run            # Rodar aplicação
make test           # Executar testes
make docker-up      # Iniciar Docker
make migrate        # Aplicar migrações
```

### Usando Poetry

```bash
poetry install                          # Instalar dependências
poetry run uvicorn main:app --reload   # Rodar app
poetry run pytest                       # Testes
poetry run alembic upgrade head        # Migrações
```

---

## Endpoints Principais

Acesse a documentação interativa: **http://localhost:8000/docs**

### Criar Contato

```bash
curl -X POST http://localhost:8000/api/v1/contacts \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Fernando de Lima Marra",
    "phone": "+55 11 95250-8823",
    "email": "joao@example.com"
  }'
```

### Listar Contatos

```bash
curl http://localhost:8000/api/v1/contacts
```

---

## Troubleshooting

### Porta 8000 já está em uso

```bash
# Mude a porta no .env
PORT=8001

# Ou mate o processo
lsof -i :8000
kill -9 <PID>
```

### Erro de conexão com banco

```bash
# Verifique se o PostgreSQL está rodando
docker-compose ps

# Reinicie o PostgreSQL
docker-compose restart postgres
```

### Dependências não instalam

```bash
# Limpe o cache e reinstale
poetry cache clear pypi --all
poetry install
```

---

## Estrutura Rápida

```
alpha-contacts/
├── app/                    # Código da aplicação
│   ├── api/v1/            # API endpoints
│   ├── core/              # Configurações
│   ├── models/            # Modelos ORM
│   ├── repositories/      # Acesso a dados
│   ├── schemas/           # Validação
│   └── services/          # Lógica de negócio
├── tests/                 # Testes
├── migrations/            # Migrações Alembic
├── main.py               # Entry point
└── docker-compose.yml    # Docker
```

---

## Próximos Passos

1. Leia o [README.md](README.md) completo
2. Explore a documentação em `/docs`
3. Execute os testes com `make test`
4. Personalize as configurações em `.env`

---

**Desenvolvido com ❤️ usando FastAPI**
