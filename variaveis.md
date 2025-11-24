# =============================================================================
# ALPHA CONTACTS - ENVIRONMENT VARIABLES
# =============================================================================
# Copie este arquivo para .env e ajuste os valores conforme necessário

# =============================================================================
# APPLICATION SETTINGS
# =============================================================================
APP_NAME=alpha-contacts
APP_VERSION=1.0.0
APP_ENV=development
DEBUG=true

# =============================================================================
# SERVER SETTINGS
# =============================================================================
HOST=0.0.0.0
PORT=8000

# =============================================================================
# DATABASE SETTINGS
# =============================================================================
# URL de conexão com PostgreSQL
# Formato: postgresql://user:password@host:port/database
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/alpha_contacts

# Configurações do pool de conexões
DATABASE_ECHO=false
DB_POOL_SIZE=5
DB_MAX_OVERFLOW=10
DB_POOL_TIMEOUT=30
DB_POOL_RECYCLE=1800

# =============================================================================
# LOGGING SETTINGS
# =============================================================================
LOG_LEVEL=INFO
LOG_FORMAT=<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>

# =============================================================================
# CORS SETTINGS
# =============================================================================
# Origens permitidas (separadas por vírgula)
CORS_ORIGINS=["http://localhost:3000","http://localhost:8000","http://127.0.0.1:3000","http://127.0.0.1:8000"]
CORS_ALLOW_CREDENTIALS=true
CORS_ALLOW_METHODS=["*"]
CORS_ALLOW_HEADERS=["*"]

# =============================================================================
# API SETTINGS
# =============================================================================
API_V1_PREFIX=/api/v1

# =============================================================================
# PAGINATION SETTINGS
# =============================================================================
DEFAULT_PAGE_SIZE=50
MAX_PAGE_SIZE=100

# =============================================================================
# NOTAS IMPORTANTES
# =============================================================================
# 1. NUNCA commite o arquivo .env no repositório Git
# 2. Em produção, use variáveis de ambiente seguras
# 3. Para Docker, ajuste DATABASE_URL para: postgresql://postgres:postgres@postgres:5432/alpha_contacts
# 4. Mantenha senhas fortes em produção
# 5. Configure LOG_LEVEL=WARNING em produção para reduzir volume de logs
