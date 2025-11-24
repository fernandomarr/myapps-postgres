"""
Agregador de routers da API v1.

Centraliza o registro de todos os routers (controllers) da versão 1 da API.
"""

from fastapi import APIRouter

from app.api.v1.controllers.contacts_controller import router as contacts_router

# Router principal da API v1
api_v1_router = APIRouter()

# Registrar todos os routers dos controllers
api_v1_router.include_router(contacts_router)

# Preparado para inclusão de novos routers no futuro
# api_v1_router.include_router(other_router)
