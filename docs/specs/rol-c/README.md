# Rol C · Conocimiento Normativo (IA, RAG, adaptador LLM y skills)

**Responsable:** Ricardo Santamaría · **Código generado al 100 % con IA** (Claude Code, Claude Opus 5.5) bajo supervisión de Ricardo · Estado: prototipo funcional, **pendiente de revisión humana** (ver `skills/revision-humana.md`).

## 1. Qué hay

```
src/asambleasegura/conocimiento_normativo/
  domain/        modelos.py (ReglaPropia, Cita, DocumentoNormativo...), citas.py, errores.py   -> solo stdlib
  application/   puertos.py (PuertoLLM, PuertoEmbeddings, repositorios), casos de uso:
                 indexar_documento, extraer_reglas (RF-02), revisar_reglas, consultar_normativa (RF-09),
                 lenguaje_publicado (ReglaAplicable para el motor), privacidad (NFR-08),
                 contenido_no_confiable (inyección), respuestas_llm (validación de JSON)
  adapters/      llm/gemini.py (real, sin probar contra el servicio), llm/simulados.py (FakeLLM),
                 llm/resiliencia.py (timeout, cortacircuitos, guardia de privacidad),
                 rag/embeddings/locales.py, rag/persistencia/{memoria,postgres}.py,
                 rag/sql/001_conocimiento_normativo.sql, api.py (router FastAPI), config.py
  cli.py         demo de punta a punta
corpus/          extracto de la Ley 675 (texto oficial, pendiente de cotejo) y reglamento FICTICIO
tests/conocimiento_normativo/   66 pruebas (63 simuladas, 2 PostgreSQL reales, 1 Gemini real omitida)
skills/auditoria-hexagonal/     skill nueva 1
skills/validacion-rag/          skill nueva 2
skills/revision-humana.md       informe de revisión humana
docs/specs/rol-c/evidencia/     salidas reales
docs/informe/                   secciones 5 y 6 del informe
```

## 2. Cómo ejecutar (desde cero)

Requisitos: Python ≥ 3.11 (probado con 3.13.18; el equipo usa 3.12). El núcleo no tiene dependencias externas.

```bash
pip install pytest                      # pruebas
pip install "psycopg[binary]>=3.2"      # opcional: PostgreSQL + pgvector
pip install fastapi httpx               # opcional: router HTTP

python3 -m pytest tests/conocimiento_normativo -v                 # 63 pasan, 3 se omiten
PYTHONPATH=src python3 -m asambleasegura.conocimiento_normativo.cli demo
PYTHONPATH=src python3 -m asambleasegura.conocimiento_normativo.cli consultar "¿Qué mayoría exige la reforma del reglamento?"
python3 skills/auditoria-hexagonal/audit_hexagonal.py src/asambleasegura
PYTHONPATH=src python3 skills/validacion-rag/validar_rag.py

# Integración real con PostgreSQL 16 + pgvector (p. ej. el contenedor del equipo):
TEST_DATABASE_URL=postgresql://usuario:clave@localhost:5432/asamblea_test python3 -m pytest -m postgres -v
# Proveedor real (no ejecutado en esta entrega):
ASAMBLEA_LLM_PROVEEDOR=gemini GEMINI_API_KEY=... ASAMBLEA_PRUEBAS_REALES=1 python3 -m pytest -m gemini -v
```

Variables de entorno: `docs/specs/rol-c/variables-entorno.env.example`. Para no pisar al Rol D, **no** se creó `.env.example` ni `pyproject.toml` en la raíz; los fragmentos para integrarlos están en esta carpeta (`variables-entorno.env.example`, `pyproject-fragmento.toml`).

## 3. Integración con los demás roles

| Con | Qué entrego | Qué necesito |
|---|---|---|
| Sebastián (Rol A, motor) | `ConsultarReglasAplicables.ejecutar(copropiedad_id, version)` → `ConjuntoReglasAplicables` con `ReglaAplicable` v1 (solo reglas confirmadas) y `version_conjunto` para RF-10 | Validar el DTO (P-08) y la ubicación de carpetas (P-06); el motor nunca debe importar `adapters/llm` (lo vigila `auditoria-hexagonal`) |
| Laura (Rol B, datos y API) | Esquema provisional `adapters/rag/sql/001_…sql` (esquema `conocimiento`, `vector(256)`, índice HNSW, vista `reglas_aplicables`, `CHECK` de revisor); router FastAPI **de referencia** `crear_router(ctx)` (los endpoints son de ella según la guía; puede descartarlo); eventos `ReglasExtraidas`, `ReglaConfirmada`, `ReglaRechazada` | Integrar el esquema en sus migraciones y alinear rutas y esquemas con el OpenAPI (P-07) |
| Juan David (Rol D, calidad) | Pruebas con marcas `simulado`, `postgres` y `gemini`; scripts de las skills con código de salida 0/1 para CI | Agregar `TEST_DATABASE_URL` al docker-compose/CI, las dependencias opcionales al `pyproject.toml` común y las variables al `.env.example` |

**No hay que esperar a nadie para probar el módulo:** funciona con dobles (FakeLLM, repositorios en memoria). Los contratos de arriba son lo único que debe acordarse antes del merge.

## 4. Decisiones provisionales (reversibles)

| ID | Decisión | Por qué | Revisar con |
|---|---|---|---|
| DP-01 | Python sin dependencias en dominio y aplicación | Hexagonal estricta; verificable con la skill 1 | Sebastián |
| DP-02 | Esquema SQL propio `conocimiento.*` | Laura aún no había publicado el esquema | Laura |
| DP-03 | Embeddings locales por hashing (256 dimensiones) | Reproducibles, sin costo y sin enviar datos (NFR-08) | Equipo (ADR-1) |
| DP-04 | Gemini como adaptador real | Es el proveedor usado en el curso; se cambia sin tocar la aplicación | Equipo (ADR-1) |
| DP-05 | Timeout de 7 s, circuito abierto tras 2 fallos y 30 s de enfriamiento | Equilibrio entre NFR-03 y NFR-06 (ver P-02) | Ricardo |
| DP-06 | Contexto organizado por carpeta (`conocimiento_normativo/{domain,application,adapters}`) | Mantiene el bounded context autocontenido | Sebastián |

## 5. Estado de los requisitos (sin maquillaje)

| Requisito | Estado | Evidencia |
|---|---|---|
| RF-02 extracción con cita, confirmación humana y bloqueo | **Implementado y probado (simulado + PostgreSQL real)**. Calidad de extracción con un LLM real: **no medida** | `test_extraccion_reglas.py`, `pytest-integracion-postgres-real.txt` |
| RF-09 consultas con cita y abstención | **Implementado y probado (simulado)**. Escenario Gherkin "15 días, art. 39": pasa con un LLM guionado; con la heurística de la demo la respuesta cita el reglamento (20 días) en lugar de la ley (P-10) | `test_consulta_rag.py`, `demo-cli-simulada.txt` |
| Adaptador LLM intercambiable | Implementado; Gemini **no ejecutado contra el servicio real** | `test_adaptador_gemini.py` |
| NFR-03 (P95 ≤ 8 s, P99 ≤ 15 s a 5 RPS) | **No medido.** Requiere proveedor real y k6 (Rol D) | — |
| NFR-06 (degradación ≤ 2 s) | **Verificado solo con dobles**: 0,003 s con el proveedor caído, 1,0 s por timeout y 0,002 s con el circuito abierto. Una primera llamada que se cuelga espera el timeout configurado (P-02) | `skill-validacion-rag.txt` (V5) |
| NFR-08 (0 datos personales al LLM) | **Verificado con casos de prueba**, con una limitación conocida (P-09). No se considera cumplido | V4, `test_ningun_dato_personal_llega_al_proveedor` |
