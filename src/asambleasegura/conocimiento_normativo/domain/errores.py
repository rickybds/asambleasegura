"""Errores de dominio del contexto Conocimiento Normativo."""


class ErrorConocimientoNormativo(Exception):
    """Base de los errores del contexto."""


class ReglaInvalida(ErrorConocimientoNormativo):
    """Una regla viola un invariante del agregado (p. ej., no tiene cita)."""


class TransicionInvalida(ErrorConocimientoNormativo):
    """Cambio de estado no permitido (p. ej., confirmar una regla ya rechazada)."""


class ReglaNoConfirmada(ErrorConocimientoNormativo):
    """Se intentó entregar al motor determinista una regla sin confirmación humana."""


class CitaNoVerificable(ErrorConocimientoNormativo):
    """La cita propuesta no aparece literalmente en la fuente."""
