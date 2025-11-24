"""
Ponto de entrada da aplicação alpha-contacts.

Configura e inicializa o servidor FastAPI com todas as rotas,
middlewares e configurações necessárias.
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from loguru import logger

from app.api.v1.routers import api_v1_router
from app.core.config import settings
from app.core.database import test_connection
from app.core.logging_config import setup_logging


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Gerenciador de ciclo de vida da aplicação.

    Executa ações na inicialização e no encerramento da aplicação.
    """
    # Startup
    logger.info("=" * 80)
    logger.info(f"Iniciando {settings.APP_NAME} v{settings.APP_VERSION}")
    logger.info(f"Ambiente: {settings.APP_ENV}")
    logger.info("=" * 80)

    # Testar conexão com banco de dados
    if test_connection():
        logger.success("Conexão com banco de dados estabelecida com sucesso")
    else:
        logger.error("FALHA ao conectar com banco de dados")

    yield

    # Shutdown
    logger.info("=" * 80)
    logger.info(f"Encerrando {settings.APP_NAME}")
    logger.info("=" * 80)


# Configurar logging antes de criar a aplicação
setup_logging()

# Criar instância FastAPI
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="""
    ## Microsserviço Alpha Contacts

    API RESTful para gerenciamento de contatos com arquitetura limpa.

    ### Funcionalidades

    * ✅ Criar novos contatos
    * ✅ Listar todos os contatos (com paginação)
    * ✅ Buscar contatos por nome
    * ✅ Obter contato específico por ID
    * ✅ Atualizar dados de contatos
    * ✅ Excluir contatos
    * ✅ Obter estatísticas dos contatos

    ### Arquitetura

    Desenvolvido seguindo Clean Architecture com:
    - **Controllers**: Handlers HTTP
    - **Services**: Lógica de negócio
    - **Repositories**: Acesso a dados
    - **Models**: Entidades ORM
    - **Schemas**: Validação e serialização

    ### Tecnologias

    - **FastAPI**: Framework web moderno e rápido
    - **SQLAlchemy**: ORM para PostgreSQL
    - **Alembic**: Gerenciamento de migrações
    - **Pydantic**: Validação de dados
    - **Loguru**: Sistema de logs estruturado
    """,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    debug=settings.DEBUG,
    lifespan=lifespan,
)

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=settings.CORS_ALLOW_CREDENTIALS,
    allow_methods=settings.CORS_ALLOW_METHODS,
    allow_headers=settings.CORS_ALLOW_HEADERS,
)


# Handler global de exceções
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """
    Handler global para exceções não tratadas.

    Garante que erros internos retornem resposta JSON consistente.
    """
    logger.error(f"Exceção não tratada: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "detail": "Erro interno do servidor",
            "type": "internal_server_error",
        },
    )


# Endpoint raiz
@app.get(
    "/",
    tags=["Health"],
    summary="Health Check",
    description="Verifica se a API está online e funcionando",
)
async def root():
    """
    Endpoint raiz para health check.

    Returns:
        dict: Informações básicas da API
    """
    return {
        "service": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "online",
        "environment": settings.APP_ENV,
        "docs": "/docs",
    }


# Endpoint de saúde detalhado
@app.get(
    "/health",
    tags=["Health"],
    summary="Health Check Detalhado",
    description="Retorna informações detalhadas sobre o estado da aplicação",
)
async def health_check():
    """
    Endpoint de health check detalhado.

    Verifica conectividade com banco de dados e outros serviços.

    Returns:
        dict: Status detalhado da aplicação
    """
    db_status = "healthy" if test_connection() else "unhealthy"

    return {
        "service": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "online",
        "environment": settings.APP_ENV,
        "database": db_status,
        "api_docs": "/docs",
    }


# Registrar routers da API v1
app.include_router(
    api_v1_router,
    prefix=settings.API_V1_PREFIX,
)

# Log de inicialização
logger.info(f"Aplicação {settings.APP_NAME} configurada com sucesso")
logger.info(f"Documentação disponível em: http://{settings.HOST}:{settings.PORT}/docs")


# Ponto de entrada para execução direta
if __name__ == "__main__":
    import uvicorn

    logger.info("Iniciando servidor via execução direta")
    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
        log_level=settings.LOG_LEVEL.lower(),
    )
