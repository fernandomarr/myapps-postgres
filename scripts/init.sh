#!/bin/bash

# Script de inicialização rápida do projeto alpha-contacts

set -e

echo "=========================================="
echo "  Alpha Contacts - Setup Inicial"
echo "=========================================="
echo ""

# Cores
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Verificar se Poetry está instalado
if ! command -v poetry &> /dev/null; then
    echo -e "${RED}Poetry não está instalado!${NC}"
    echo "Instale com: curl -sSL https://install.python-poetry.org | python3 -"
    exit 1
fi

echo -e "${GREEN}✓ Poetry encontrado${NC}"

# Instalar dependências
echo ""
echo -e "${YELLOW}Instalando dependências...${NC}"
poetry install

# Copiar .env.example para .env se não existir
if [ ! -f .env ]; then
    echo ""
    echo -e "${YELLOW}Criando arquivo .env...${NC}"
    cp .env.example .env
    echo -e "${GREEN}✓ Arquivo .env criado${NC}"
    echo -e "${YELLOW}⚠ Configure as variáveis de ambiente em .env${NC}"
else
    echo -e "${GREEN}✓ Arquivo .env já existe${NC}"
fi

echo ""
echo -e "${GREEN}=========================================="
echo "  Setup concluído com sucesso!"
echo "==========================================${NC}"
echo ""
echo "Próximos passos:"
echo ""
echo "1. Configure o arquivo .env com suas credenciais"
echo "2. Inicie o PostgreSQL:"
echo -e "   ${YELLOW}docker-compose up -d postgres${NC}"
echo ""
echo "3. Aplique as migrações:"
echo -e "   ${YELLOW}poetry run alembic upgrade head${NC}"
echo ""
echo "4. Inicie a aplicação:"
echo -e "   ${YELLOW}poetry run uvicorn main:app --reload${NC}"
echo ""
echo "Ou use Docker Compose para tudo:"
echo -e "   ${YELLOW}docker-compose up -d${NC}"
echo ""
echo "Documentação: http://localhost:8000/docs"
echo ""
