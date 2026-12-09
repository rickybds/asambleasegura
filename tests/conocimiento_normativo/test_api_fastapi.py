"""Integración del adaptador FastAPI (en proceso, LLM SIMULADO, repositorios en memoria)."""

from __future__ import annotations

import pytest

fastapi = pytest.importorskip("fastapi")
from fastapi import FastAPI  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from asambleasegura.conocimiento_normativo.adapters.api import crear_router  # noqa: E402
from asambleasegura.conocimiento_normativo.adapters.config import cargar_documento, construir_contexto  # noqa: E402
from asambleasegura.conocimiento_normativo.adapters.llm.simulados import LLMHeuristicoLocal  # noqa: E402

from .conftest import COPROPIEDAD, NOMBRES, RAIZ  # noqa: E402

pytestmark = pytest.mark.simulado


@pytest.fixture
def cliente(monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    ctx = construir_contexto(NOMBRES, llm_base=LLMHeuristicoLocal())
    ctx.indexar.ejecutar(cargar_documento(RAIZ / "corpus" / "ley_675_2001_extracto.md"))
    app = FastAPI()
    app.include_router(crear_router(ctx), prefix="/api/v1")
    return TestClient(app)


def test_flujo_http_extraer_confirmar_y_consultar(cliente):
    ruta = str(RAIZ / "corpus" / "reglamento_ficticio_conjunto_los_almendros.md")
    r = cliente.post("/api/v1/reglamentos/extracciones", json={"ruta_documento": ruta, "copropiedad_id": COPROPIEDAD})
    assert r.status_code == 201
    reglas = r.json()
    assert reglas and all(x["estado"] in ("pendiente de confirmación", "ambigua") for x in reglas)

    vacio = cliente.get(f"/api/v1/copropiedades/{COPROPIEDAD}/reglas-aplicables/2025-01").json()
    assert vacio["reglas"] == []

    regla_60 = next(x for x in reglas if x["umbral_porcentaje"] == 60.0)
    ok = cliente.post(f"/api/v1/reglas/{regla_60['id']}/confirmacion", json={"revisor": "ricardo"})
    assert ok.status_code == 200 and ok.json()["estado"] == "confirmada"
    otra = cliente.post(f"/api/v1/reglas/{regla_60['id']}/confirmacion", json={"revisor": "ricardo"})
    assert otra.status_code == 409

    aplicables = cliente.get(f"/api/v1/copropiedades/{COPROPIEDAD}/reglas-aplicables/2025-01").json()
    assert [x["regla_id"] for x in aplicables["reglas"]] == [regla_60["id"]]

    c = cliente.post("/api/v1/normativa/consultas",
                     json={"pregunta": "¿Qué tasa de interés de mora puede cobrar el conjunto?", "copropiedad_id": COPROPIEDAD})
    assert c.status_code == 200 and c.json()["abstencion"] is True


def test_regla_inexistente_da_404_y_revisor_vacio_da_422(cliente):
    assert cliente.post("/api/v1/reglas/no-existe/confirmacion", json={"revisor": "r"}).status_code == 404
    assert cliente.post("/api/v1/reglas/x/confirmacion", json={"revisor": ""}).status_code == 422


def test_no_permite_leer_archivos_fuera_del_corpus(cliente):
    r = cliente.post("/api/v1/reglamentos/extracciones", json={"ruta_documento": "/etc/passwd", "copropiedad_id": "x"})
    assert r.status_code == 400
