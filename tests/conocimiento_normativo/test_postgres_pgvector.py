"""Integración REAL con PostgreSQL + pgvector (no simulada).

Se ejecuta solo si existe TEST_DATABASE_URL (p. ej. el contenedor de Juan David).
Usa una base de datos desechable: borra el esquema 'conocimiento' al empezar.
"""

from __future__ import annotations

import os

import pytest

from asambleasegura.conocimiento_normativo.application.consultar_normativa import ConsultarNormativa
from asambleasegura.conocimiento_normativo.application.extraer_reglas import ExtraerReglasDelReglamento
from asambleasegura.conocimiento_normativo.application.indexar_documento import IndexarDocumentoNormativo
from asambleasegura.conocimiento_normativo.application.lenguaje_publicado import ConsultarReglasAplicables
from asambleasegura.conocimiento_normativo.application.revisar_reglas import RevisarReglaPropia
from asambleasegura.conocimiento_normativo.domain.modelos import EstadoRegla
from asambleasegura.conocimiento_normativo.adapters.llm.simulados import LLMHeuristicoLocal

from .conftest import COPROPIEDAD

URL = os.getenv("TEST_DATABASE_URL")
pytestmark = [pytest.mark.postgres, pytest.mark.skipif(not URL, reason="requiere TEST_DATABASE_URL")]


@pytest.fixture
def conexion():
    psycopg = pytest.importorskip("psycopg")
    from asambleasegura.conocimiento_normativo.adapters.rag.persistencia.postgres import aplicar_esquema

    c = psycopg.connect(URL)
    with c.cursor() as cur:
        cur.execute("DROP SCHEMA IF EXISTS conocimiento CASCADE")
    c.commit()
    aplicar_esquema(c)
    yield c
    c.close()


def test_flujo_completo_en_postgres(conexion, ley, reglamento, embeddings, guardia, reloj):
    from asambleasegura.conocimiento_normativo.adapters.rag.persistencia.postgres import (
        PostgresConocimiento,
        PostgresReglas,
    )

    repo, reglas = PostgresConocimiento(conexion), PostgresReglas(conexion)
    indexar = IndexarDocumentoNormativo(repo, embeddings, guardia)
    indexar.ejecutar(ley)
    indexar.ejecutar(reglamento)

    vector = embeddings.embeber(["¿Con cuánta antelación se convoca la asamblea ordinaria?"])[0]
    ids = [r.fragmento.id for r in repo.buscar_similares(vector, 4, COPROPIEDAD)]
    assert "ley_675_2001_extracto@senado-consulta-2026-12-08#art-39" in ids
    # Aislamiento: el reglamento de una copropiedad no aparece para otra.
    otros = repo.buscar_similares(vector, 20, "otra-copropiedad")
    assert all(r.fragmento.copropiedad_id is None for r in otros)

    res = ExtraerReglasDelReglamento(LLMHeuristicoLocal(), reglas, guardia).ejecutar(reglamento)
    assert reglas.listar(COPROPIEDAD, "2025-01", EstadoRegla.CONFIRMADA) == []
    regla = next(r for r in res.reglas if r.umbral_porcentaje == 60.0)
    RevisarReglaPropia(reglas, reloj).confirmar(regla.id, revisor="ricardo")
    conjunto = ConsultarReglasAplicables(reglas).ejecutar(COPROPIEDAD, "2025-01")
    assert [r.regla_id for r in conjunto.reglas] == [regla.id]

    with conexion.cursor() as cur:
        cur.execute("SELECT count(*) FROM conocimiento.reglas_aplicables")
        assert cur.fetchone()[0] == 1

    r = ConsultarNormativa(repo, embeddings, LLMHeuristicoLocal(), guardia).ejecutar(
        "¿Qué tasa de interés de mora puede cobrar el conjunto?", COPROPIEDAD)
    assert r.abstencion


def test_la_base_impide_confirmar_sin_revisor(conexion):
    with conexion.cursor() as cur, pytest.raises(Exception):
        cur.execute(
            """INSERT INTO conocimiento.regla_propia (id, copropiedad_id, documento_id, version_reglamento,
               tipo, asunto, descripcion, estado, origen, cita)
               VALUES ('x','c','d','v','otra','a','d','confirmada','test','{"texto":"abc"}')""")
    conexion.rollback()
