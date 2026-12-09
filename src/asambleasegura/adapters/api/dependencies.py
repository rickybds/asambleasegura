"""Puntos de inyección de dependencias para los routers.

Cada función devuelve la implementación de un puerto de ``application.ports``.
Aquí solo se declaran los *seams*: lanzan ``NotImplementedError`` a propósito.
El Rol A provee los casos de uso concretos y el Rol D sobrescribe estas
dependencias con ``app.dependency_overrides`` (o reemplazando estos cuerpos) al
cablear la app con los repositorios reales.

Así los routers tipan contra los puertos y no construyen nada: la BD y los
adaptadores de salida quedan fuera de la capa web.
"""

from __future__ import annotations

from ...application.ports import (
    CargarReglamento,
    ConfirmarRegla,
    CrearAsamblea,
    EjecutarAuditoria,
    ListarReglas,
    ObtenerInformeAuditoria,
    RegistrarCopropiedad,
    ResponderConsulta,
)

_SIN_CABLEAR = (
    "Caso de uso no cableado. El Rol D debe sobrescribir esta dependencia con "
    "app.dependency_overrides (ver composition root)."
)


def get_registrar_copropiedad() -> RegistrarCopropiedad:
    raise NotImplementedError(_SIN_CABLEAR)


def get_cargar_reglamento() -> CargarReglamento:
    raise NotImplementedError(_SIN_CABLEAR)


def get_listar_reglas() -> ListarReglas:
    raise NotImplementedError(_SIN_CABLEAR)


def get_confirmar_regla() -> ConfirmarRegla:
    raise NotImplementedError(_SIN_CABLEAR)


def get_crear_asamblea() -> CrearAsamblea:
    raise NotImplementedError(_SIN_CABLEAR)


def get_ejecutar_auditoria() -> EjecutarAuditoria:
    raise NotImplementedError(_SIN_CABLEAR)


def get_obtener_informe_auditoria() -> ObtenerInformeAuditoria:
    raise NotImplementedError(_SIN_CABLEAR)


def get_responder_consulta() -> ResponderConsulta:
    raise NotImplementedError(_SIN_CABLEAR)
