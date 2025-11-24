"""Controllers package - Handlers HTTP da API."""

from app.api.v1.controllers.contacts_controller import router as contacts_router

__all__ = ["contacts_router"]
