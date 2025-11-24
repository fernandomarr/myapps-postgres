# Multi-stage Dockerfile para otimização de tamanho e segurança

# =============================================================================
# Stage 1: Builder - Instala dependências
# =============================================================================
FROM python:3.11-slim as builder

# Metadados
LABEL maintainer="Alpha Team"
LABEL description="Microsserviço alpha-contacts - Clean Architecture"

# Variáveis de ambiente para Python
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    POETRY_VERSION=1.7.1 \
    POETRY_HOME="/opt/poetry" \
    POETRY_NO_INTERACTION=1 \
    POETRY_VIRTUALENVS_IN_PROJECT=true \
    POETRY_VIRTUALENVS_CREATE=true

# Adicionar Poetry ao PATH
ENV PATH="$POETRY_HOME/bin:$PATH"

# Instalar dependências do sistema necessárias
RUN apt-get update && apt-get install -y \
    curl \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Instalar Poetry
RUN curl -sSL https://install.python-poetry.org | python3 -

# Definir diretório de trabalho
WORKDIR /app

# Copiar arquivos de dependências
COPY pyproject.toml poetry.lock* ./

# Instalar dependências do projeto (sem dev dependencies)
RUN poetry install --only main --no-root --no-directory

# =============================================================================
# Stage 2: Runtime - Imagem final otimizada
# =============================================================================
FROM python:3.11-slim as runtime

# Variáveis de ambiente
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PATH="/app/.venv/bin:$PATH"

# Instalar apenas dependências runtime necessárias
RUN apt-get update && apt-get install -y \
    libpq5 \
    && rm -rf /var/lib/apt/lists/*

# Criar usuário não-root para segurança
RUN groupadd -r appuser && useradd -r -g appuser appuser

# Definir diretório de trabalho
WORKDIR /app

# Copiar virtual environment do builder
COPY --from=builder /app/.venv /app/.venv

# Copiar código da aplicação
COPY --chown=appuser:appuser . .

# Criar diretório de logs
RUN mkdir -p /app/logs && chown -R appuser:appuser /app/logs

# Mudar para usuário não-root
USER appuser

# Expor porta da aplicação
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD python -c "import requests; requests.get('http://localhost:8000/health')" || exit 1

# Comando para iniciar a aplicação
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
