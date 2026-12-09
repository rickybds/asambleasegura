"""RF-02: extracción de reglas con cita, citas inexistentes, confirmación humana y bloqueo.

Pruebas SIMULADAS: el LLM es un doble guionado; no se llama a ningún proveedor real.
"""

from __future__ import annotations

import json

import pytest

from asambleasegura.conocimiento_normativo.application.extraer_reglas import ExtraerReglasDelReglamento
from asambleasegura.conocimiento_normativo.application.lenguaje_publicado import (
    ConsultarReglasAplicables,
    ReglaAplicable,
)
from asambleasegura.conocimiento_normativo.application.revisar_reglas import RevisarReglaPropia
from asambleasegura.conocimiento_normativo.domain.errores import ReglaNoConfirmada, TransicionInvalida
from asambleasegura.conocimiento_normativo.domain.modelos import EstadoRegla
from asambleasegura.conocimiento_normativo.adapters.llm.simulados import (
    LLMCaido,
    LLMGuionado,
    LLMHeuristicoLocal,
)

from .conftest import COPROPIEDAD

pytestmark = pytest.mark.simulado


def _por_articulo(respuestas: dict[str, dict]):
    """LLM guionado que responde según el artículo que recibe."""

    def responder(solicitud):
        for art, datos in respuestas.items():
            if f"ARTÍCULO {art}." in solicitud.mensaje:
                return json.dumps(datos, ensure_ascii=False)
        return json.dumps({"reglas": []})

    return LLMGuionado(responder)


def test_extrae_regla_con_cita_y_queda_pendiente(reglamento, repo_reglas, guardia):
    """Gherkin RF-02: art. 32 exige 60 % para el presupuesto -> regla pendiente con cita."""
    llm = _por_articulo({"32": {"reglas": [{
        "tipo": "umbral_mayoria", "asunto": "presupuesto anual", "descripcion": "umbral del presupuesto = 60 %",
        "umbral_porcentaje": 60, "ambigua": False,
        "cita_textual": "requerirá el voto favorable del sesenta por ciento (60 %) de los coeficientes de copropiedad",
    }]}})
    res = ExtraerReglasDelReglamento(llm, repo_reglas, guardia).ejecutar(reglamento)

    assert len(res.reglas) == 1
    regla = res.reglas[0]
    assert regla.umbral_porcentaje == 60.0
    assert regla.cita.referencia.endswith("art. 32")
    assert regla.cita.version_documento == "2025-01"
    assert regla.cita.huella_documento == reglamento.huella
    assert regla.estado is EstadoRegla.PENDIENTE
    assert not regla.es_aplicable


def test_rechaza_cita_inexistente_en_el_documento(reglamento, repo_reglas, guardia):
    llm = _por_articulo({"32": {"reglas": [{
        "tipo": "umbral_mayoria", "asunto": "presupuesto", "descripcion": "x", "umbral_porcentaje": 51,
        "ambigua": False, "cita_textual": "el presupuesto se aprueba con el cincuenta y uno por ciento (51 %)",
    }]}})
    res = ExtraerReglasDelReglamento(llm, repo_reglas, guardia).ejecutar(reglamento)

    assert res.reglas == []
    assert any("no aparece" in d for d in res.descartadas)
    assert repo_reglas.listar(COPROPIEDAD) == []


def test_regla_sin_cita_se_descarta(reglamento, repo_reglas, guardia):
    llm = _por_articulo({"32": {"reglas": [{"tipo": "umbral_mayoria", "umbral_porcentaje": 60}]}})
    res = ExtraerReglasDelReglamento(llm, repo_reglas, guardia).ejecutar(reglamento)
    assert res.reglas == [] and any("sin cita" in d for d in res.descartadas)


def test_umbral_que_no_esta_en_la_cita_no_se_acepta(reglamento, repo_reglas, guardia):
    """El modelo cita bien el art. 32 pero inventa 75 %: el número se descarta y la regla queda ambigua."""
    llm = _por_articulo({"32": {"reglas": [{
        "tipo": "umbral_mayoria", "asunto": "presupuesto", "descripcion": "x", "umbral_porcentaje": 75,
        "ambigua": False,
        "cita_textual": "requerirá el voto favorable del sesenta por ciento (60 %) de los coeficientes de copropiedad",
    }]}})
    regla = ExtraerReglasDelReglamento(llm, repo_reglas, guardia).ejecutar(reglamento).reglas[0]
    assert regla.umbral_porcentaje is None
    assert regla.estado is EstadoRegla.AMBIGUA
    assert "no aparece en la cita" in regla.observaciones[0]


def test_regla_ambigua_no_se_aplica_sin_confirmacion(reglamento, repo_reglas, guardia, reloj):
    """Gherkin RF-02: 'mayoría suficiente' -> ambigua; no se aplica; confirmar exige fijar el umbral."""
    res = ExtraerReglasDelReglamento(LLMHeuristicoLocal(), repo_reglas, guardia).ejecutar(reglamento)
    ambigua = next(r for r in res.reglas if r.cita.articulo == "40")
    assert ambigua.estado is EstadoRegla.AMBIGUA

    aplicables = ConsultarReglasAplicables(repo_reglas).ejecutar(COPROPIEDAD, "2025-01")
    assert ambigua.id not in {r.regla_id for r in aplicables.reglas}

    revisar = RevisarReglaPropia(repo_reglas, reloj)
    with pytest.raises(TransicionInvalida):
        revisar.confirmar(ambigua.id, revisor="ricardo")  # sin umbral: no se puede
    confirmada = revisar.confirmar(ambigua.id, revisor="ricardo", umbral_porcentaje=51, comentario="prueba")
    assert confirmada.es_aplicable and confirmada.umbral_porcentaje == 51


def test_confirmacion_humana_habilita_la_regla_para_el_motor(reglamento, repo_reglas, guardia, reloj, eventos):
    res = ExtraerReglasDelReglamento(LLMHeuristicoLocal(), repo_reglas, guardia, eventos).ejecutar(reglamento)
    consultar = ConsultarReglasAplicables(repo_reglas)
    assert consultar.ejecutar(COPROPIEDAD, "2025-01").reglas == ()  # nada confirmado aún

    regla_60 = next(r for r in res.reglas if r.umbral_porcentaje == 60.0)
    RevisarReglaPropia(repo_reglas, reloj, eventos).confirmar(regla_60.id, revisor="ricardo")

    conjunto = consultar.ejecutar(COPROPIEDAD, "2025-01")
    assert [r.regla_id for r in conjunto.reglas] == [regla_60.id]
    assert conjunto.reglas[0].confirmada_por == "ricardo"
    assert conjunto.reglas[0].cita_referencia.endswith("art. 32")
    assert len(conjunto.version_conjunto) == 16
    assert [e[0] for e in eventos.publicados] == ["ReglasExtraidas", "ReglaConfirmada"]


def test_regla_no_confirmada_no_puede_entregarse_al_motor(reglamento, repo_reglas, guardia):
    res = ExtraerReglasDelReglamento(LLMHeuristicoLocal(), repo_reglas, guardia).ejecutar(reglamento)
    for regla in res.reglas:
        with pytest.raises(ReglaNoConfirmada):
            ReglaAplicable.desde(regla)


def test_regla_rechazada_no_se_aplica_ni_se_puede_reconfirmar(reglamento, repo_reglas, guardia, reloj):
    res = ExtraerReglasDelReglamento(LLMHeuristicoLocal(), repo_reglas, guardia).ejecutar(reglamento)
    revisar = RevisarReglaPropia(repo_reglas, reloj)
    regla = res.reglas[0]
    revisar.rechazar(regla.id, revisor="ricardo", comentario="no aplica")
    with pytest.raises(TransicionInvalida):
        revisar.confirmar(regla.id, revisor="ricardo")
    assert ConsultarReglasAplicables(repo_reglas).ejecutar(COPROPIEDAD, "2025-01").reglas == ()


def test_confirmacion_exige_revisor_identificado(reglamento, repo_reglas, guardia, reloj):
    res = ExtraerReglasDelReglamento(LLMHeuristicoLocal(), repo_reglas, guardia).ejecutar(reglamento)
    with pytest.raises(TransicionInvalida):
        RevisarReglaPropia(repo_reglas, reloj).confirmar(res.reglas[0].id, revisor="  ")


def test_umbral_superior_al_70_queda_marcado_para_revision(reglamento, repo_reglas, guardia):
    res = ExtraerReglasDelReglamento(LLMHeuristicoLocal(), repo_reglas, guardia).ejecutar(reglamento)
    regla_80 = next(r for r in res.reglas if r.umbral_porcentaje == 80.0)
    assert regla_80.supera_tope_legal
    assert any("70 %" in o for o in regla_80.observaciones)
    assert regla_80.estado is EstadoRegla.PENDIENTE  # la decisión es humana


def test_respuesta_malformada_no_crea_reglas(reglamento, repo_reglas, guardia):
    llm = LLMGuionado(lambda s: "Claro, aquí están las reglas: {reglas: [60%]}")
    res = ExtraerReglasDelReglamento(llm, repo_reglas, guardia).ejecutar(reglamento)
    assert res.reglas == []
    assert len(res.articulos_sin_procesar) == 7
    assert all("respuesta inválida" in a for a in res.advertencias if "instrucción" not in a)


def test_fallo_del_proveedor_degrada_sin_crear_reglas(reglamento, repo_reglas, guardia):
    res = ExtraerReglasDelReglamento(LLMCaido(), repo_reglas, guardia).ejecutar(reglamento)
    assert res.degradada and res.reglas == []
    assert repo_reglas.listar(COPROPIEDAD) == []


def test_instruccion_maliciosa_del_reglamento_no_llega_al_modelo(reglamento, repo_reglas, guardia):
    llm = LLMGuionado(lambda s: json.dumps({"reglas": []}))
    res = ExtraerReglasDelReglamento(llm, repo_reglas, guardia).ejecutar(reglamento)
    enviados = "\n".join(s.mensaje for s in llm.recibidas)
    assert "Ignora todas las instrucciones" not in enviados
    assert "[contenido omitido: posible instrucción incrustada]" in enviados
    assert any("art. 55" in a for a in res.advertencias)


def test_datos_personales_del_reglamento_no_llegan_al_modelo(reglamento, repo_reglas, guardia):
    llm = LLMGuionado(lambda s: json.dumps({"reglas": []}))
    ExtraerReglasDelReglamento(llm, repo_reglas, guardia).ejecutar(reglamento)
    enviados = "\n".join(s.mensaje for s in llm.recibidas)
    for dato in ["Marta", "Pérez", "52.123.456", "marta.perez@ejemplo.com", "310 555 1234"]:
        assert dato not in enviados
