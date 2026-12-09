# AsambleaSegura

Pre-auditoría de validez y riesgo de impugnación de asambleas de copropiedad en Colombia (Ley 675 de 2001 y reglamento propio). Entrega 1, versión 0.1.0.

## Grupo 05
**Integrantes:**

```
* Sebastián Morales Devia (sebastian.morales@segurosbolivar.com)
* Laura Nataly Cetina Siqueira (lcetina@unal.edu.co)
* Ricardo Santamaria (ricardosantamaria@outlook.com)
* Juan David Gonzalez Munoz (judgonzalezmu@unal.edu.co)
```




## Estructura

```
docs/specs/
  00-contexto-y-alcance.md      problema, solución y alcance
  01-evidencia-inexistencia.md  matriz de competidores y brechas
  02-dominio-ddd.md             bounded contexts, lenguaje ubicuo, agregados
  sdd/requisitos.md             RF, NFR cuantitativos y ambigüedades
  features/*.feature            escenarios Gherkin (criterios de aceptación)
  diagrams/*.mmd                fuentes Mermaid
  rtm.csv                       matriz de trazabilidad (derivada)
  prompt-logbook.md             bitácora de IA, skills y correcciones
  hallazgos.md                  defectos, ambigüedades y lecciones
  evidencia/                    salidas reales de las verificaciones
skills/
  ddd-impacto-bdd/              skill 1 (SKILL.md + impact_scan.py)
  rtm-auditoria/                skill 2 (SKILL.md + audit_rtm.py)
```

## Cambios del Entregable 2 — Datos y API (Laura Cetina)

Rama `entregable-2`. Aporte de **Laura Cetina** a la capa de datos y al contrato de la API (código generado con IA y revisado):

- **Modelo de datos** (`src/asambleasegura/adapters/db/models.py`): modelos SQLAlchemy 2.x de los cuatro agregados (Copropiedad, Reglamento versionado, Asamblea, Auditoría de validez) sobre PostgreSQL 16 + pgvector, con los invariantes del dominio (coeficientes suman 100 % ± 0,01, umbral ≤ 70 %, cita obligatoria, inmutabilidad de la auditoría emitida).
- **Migración inicial** (`src/asambleasegura/adapters/db/alembic/versions/0001_inicial.py`): esquema y triggers de las invariantes que no caben en un `CHECK` de fila.
- **Contratos de la API REST** (`src/asambleasegura/adapters/api/schemas.py` y `routers/`): esquemas Pydantic y routers FastAPI de los 8 endpoints (RF-01..RF-10); los routers no acceden a la BD directamente (arquitectura hexagonal). OpenAPI exportado en `docs/entrega2/openapi.json`.
- **Contratos de eventos de dominio** (`docs/specs/sdd/04-diseno-detallado.md`): `ReglamentoCargado`, `ReglaConfirmada`, `AuditoriaEmitida`.
- **Diagramas** (`docs/specs/diagrams/`): entidad-relación (`er-modelo-datos`) y tres de secuencia (`seq-carga-reglas`, `seq-auditoria-completa`, `seq-consulta-rag`).
- **Pruebas de contrato** (`tests/test_api_contratos.py`).

> Cambios realizados por Laura Cetina.

## Verificar la consistencia (solo requiere Python 3)

```bash
python3 skills/rtm-auditoria/audit_rtm.py --check
python3 skills/ddd-impacto-bdd/impact_scan.py "segunda convocatoria"
```

## Estado
- [x] Evidencia de inexistencia · [x] DDD · [x] Requisitos y NFRs · [x] Gherkin (35 escenarios) · [x] RTM · [x] 2 skills validadas · [x] Bitácora y hallazgos
- [ ] Verificación de la ley contra el texto oficial · [ ] PDF `grupo-X-e1.pdf` · [ ] Tag `v0.1.0`
