"""Ensamblado de la aplicación FastAPI.

Registra los routers y los manejadores de error. No cablea casos de uso: el
*composition root* (Rol D) sobrescribe las dependencias de ``dependencies.py``
con ``app.dependency_overrides`` o reemplazando sus cuerpos. FastAPI expone el
contrato en ``/openapi.json`` y ``/docs``.
"""

from __future__ import annotations

from fastapi import FastAPI

from .errors import registrar_manejadores
from .routers import (
    asambleas_router,
    auditorias_router,
    consultas_router,
    copropiedades_router,
    reglas_router,
)


def crear_app() -> FastAPI:
    app = FastAPI(
        title="AsambleaSegura API",
        version="0.1.0",
        description=(
            "Pre-auditoría de validez y riesgo de impugnación de asambleas de "
            "copropiedad (Ley 675 de 2001)."
        ),
    )

    registrar_manejadores(app)

    app.include_router(copropiedades_router)
    app.include_router(reglas_router)
    app.include_router(asambleas_router)
    app.include_router(auditorias_router)
    app.include_router(consultas_router)

    return app


app = crear_app()
