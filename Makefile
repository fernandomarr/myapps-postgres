# Makefile para comandos comuns do projeto alpha-contacts

.PHONY: help install run test clean docker-up docker-down migrate format lint

# Cores para output
GREEN  := $(shell tput -Txterm setaf 2)
YELLOW := $(shell tput -Txterm setaf 3)
WHITE  := $(shell tput -Txterm setaf 7)
RESET  := $(shell tput -Txterm sgr0)

# Ajuda
help: ## Mostra esta mensagem de ajuda
	@echo ''
	@echo 'Uso:'
	@echo '  ${YELLOW}make${RESET} ${GREEN}<target>${RESET}'
	@echo ''
	@echo 'Targets:'
	@awk 'BEGIN {FS = ":.*?## "} /^[a-zA-Z_-]+:.*?## / {printf "  ${YELLOW}%-15s${GREEN}%s${RESET}\n", $$1, $$2}' $(MAKEFILE_LIST)

install: ## Instala dependências com Poetry
	@echo "${GREEN}Instalando dependências...${RESET}"
	poetry install

install-dev: ## Instala dependências incluindo dev
	@echo "${GREEN}Instalando dependências de desenvolvimento...${RESET}"
	poetry install --with dev

run: ## Executa a aplicação localmente
	@echo "${GREEN}Iniciando aplicação...${RESET}"
	poetry run uvicorn main:app --reload

run-prod: ## Executa a aplicação em modo produção
	@echo "${GREEN}Iniciando aplicação em modo produção...${RESET}"
	poetry run uvicorn main:app --host 0.0.0.0 --port 8000

test: ## Executa os testes
	@echo "${GREEN}Executando testes...${RESET}"
	poetry run pytest

test-cov: ## Executa os testes com cobertura
	@echo "${GREEN}Executando testes com cobertura...${RESET}"
	poetry run pytest --cov=app --cov-report=html --cov-report=term

migrate: ## Aplica migrações do banco de dados
	@echo "${GREEN}Aplicando migrações...${RESET}"
	poetry run alembic upgrade head

migrate-create: ## Cria nova migração
	@read -p "Nome da migração: " name; \
	poetry run alembic revision --autogenerate -m "$$name"

migrate-down: ## Reverte última migração
	@echo "${YELLOW}Revertendo última migração...${RESET}"
	poetry run alembic downgrade -1

format: ## Formata o código com Black e isort
	@echo "${GREEN}Formatando código...${RESET}"
	poetry run black app/ tests/
	poetry run isort app/ tests/

lint: ## Executa linting (Flake8 e MyPy)
	@echo "${GREEN}Executando linting...${RESET}"
	poetry run flake8 app/ tests/
	poetry run mypy app/

docker-build: ## Build da imagem Docker
	@echo "${GREEN}Construindo imagem Docker...${RESET}"
	docker-compose build

docker-up: ## Inicia containers Docker
	@echo "${GREEN}Iniciando containers...${RESET}"
	docker-compose up -d

docker-down: ## Para containers Docker
	@echo "${YELLOW}Parando containers...${RESET}"
	docker-compose down

docker-logs: ## Mostra logs dos containers
	docker-compose logs -f

docker-shell: ## Abre shell no container da API
	docker-compose exec api bash

clean: ## Remove arquivos temporários
	@echo "${YELLOW}Limpando arquivos temporários...${RESET}"
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	find . -type d -name ".pytest_cache" -exec rm -rf {} +
	find . -type d -name ".mypy_cache" -exec rm -rf {} +
	rm -rf htmlcov/
	rm -rf dist/
	rm -rf build/
	rm -f .coverage
	rm -f test.db

clean-all: clean ## Remove tudo incluindo venv
	@echo "${YELLOW}Removendo ambiente virtual...${RESET}"
	rm -rf .venv/

db-create: ## Cria banco de dados
	@echo "${GREEN}Criando banco de dados...${RESET}"
	createdb alpha_contacts

db-drop: ## Remove banco de dados
	@echo "${YELLOW}Removendo banco de dados...${RESET}"
	dropdb alpha_contacts

db-reset: db-drop db-create migrate ## Reseta banco de dados
	@echo "${GREEN}Banco de dados resetado!${RESET}"

setup: install db-create migrate ## Setup completo do projeto
	@echo "${GREEN}Setup completo!${RESET}"
	@echo "${YELLOW}Execute 'make run' para iniciar a aplicação${RESET}"

.DEFAULT_GOAL := help
