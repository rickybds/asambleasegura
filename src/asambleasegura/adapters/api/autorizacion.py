"""Control de acceso por copropiedad (Rol C · E3, vector V2 / IDOR).

Primer nivel de autorización para un prototipo sin autenticación de usuarios:
la cabecera ``X-Copropiedad-Id`` declara la copropiedad del solicitante y toda
operación sobre un recurso de otra copropiedad se rechaza con 403, sin revelar
si el recurso existe ni su contenido.

Limitación documentada (05-modelado-amenazas.md): la cabecera no es una
credencial. Si no llega, se conserva el comportamiento anterior para no romper
los clientes y pruebas existentes; en producción debe sustituirse por un token
firmado que traiga la copropiedad como claim y volverse obligatoria.
"""

from __future__ import annotations

from typing import Callable
from uuid import UUID

from fastapi import Header, HTTPException, status

HEADER_COPROPIEDAD = "X-Copropiedad-Id"

ResolverCopropiedad = Callable[[UUID], "UUID | str | None"]


def copropiedad_solicitante(
    x_copropiedad_id: str | None = Header(default=None, alias=HEADER_COPROPIEDAD),
) -> UUID | None:
    """Lee la copropiedad del solicitante; una cabecera que no es UUID da 422."""
    if x_copropiedad_id is None:
        return None
    try:
        return UUID(x_copropiedad_id.strip())
    except ValueError as exc:
        raise HTTPException(
            status_code=422,
            detail=f"{HEADER_COPROPIEDAD} debe ser un UUID.",
        ) from exc


def exigir_misma_copropiedad(solicitante: UUID | None, recurso: UUID | str | None) -> None:
    """403 si el solicitante declaró una copropiedad distinta a la del recurso."""
    if solicitante is None or recurso is None:
        return
    if str(solicitante) != str(recurso):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="El recurso pertenece a otra copropiedad.",
        )
