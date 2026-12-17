"""Router de asambleas: creación y disparo de auditoría (RF-03..RF-08)."""

from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, status

from ....application.dto import EjecutarAuditoriaCmd
from ....application.ports import CrearAsamblea, EjecutarAuditoria
from .. import mappers
from ..autorizacion import ResolverCopropiedad, copropiedad_solicitante, exigir_misma_copropiedad
from ..dependencies import (
    get_crear_asamblea,
    get_ejecutar_auditoria,
    get_resolver_copropiedad_de_asamblea,
)
from ..schemas import AsambleaIn, AsambleaOut, ErrorOut, InformeAuditoriaOut

router = APIRouter(prefix="/asambleas", tags=["asambleas"])


@router.post(
    "",
    response_model=AsambleaOut,
    status_code=status.HTTP_201_CREATED,
    summary="Crear asamblea con convocatoria, asistentes y votaciones",
    responses={
        status.HTTP_400_BAD_REQUEST: {"model": ErrorOut},
        status.HTTP_404_NOT_FOUND: {"model": ErrorOut},
    },
)
def crear_asamblea(
    body: AsambleaIn,
    caso_uso: CrearAsamblea = Depends(get_crear_asamblea),
    solicitante: UUID | None = Depends(copropiedad_solicitante),
) -> AsambleaOut:
    """RF-03..RF-05. 403 si se crea a nombre de otra copropiedad."""
    exigir_misma_copropiedad(solicitante, body.copropiedad_id)
    resultado = caso_uso.ejecutar(mappers.a_crear_asamblea(body))
    return mappers.de_asamblea(resultado)


@router.post(
    "/{asamblea_id}/auditoria",
    response_model=InformeAuditoriaOut,
    status_code=status.HTTP_201_CREATED,
    summary="Ejecutar auditoría completa",
    responses={
        status.HTTP_404_NOT_FOUND: {"model": ErrorOut},
        status.HTTP_409_CONFLICT: {"model": ErrorOut},
    },
)
def ejecutar_auditoria(
    asamblea_id: UUID,
    caso_uso: EjecutarAuditoria = Depends(get_ejecutar_auditoria),
    solicitante: UUID | None = Depends(copropiedad_solicitante),
    copropiedad_de: ResolverCopropiedad = Depends(get_resolver_copropiedad_de_asamblea),
) -> InformeAuditoriaOut:
    """RF-03..RF-08. Devuelve el informe recién emitido; cada hallazgo con cita.
    403 si la asamblea es de otra copropiedad."""
    if solicitante is not None:
        exigir_misma_copropiedad(solicitante, copropiedad_de(asamblea_id))
    informe = caso_uso.ejecutar(EjecutarAuditoriaCmd(asamblea_id=asamblea_id))
    return mappers.de_informe(informe)
