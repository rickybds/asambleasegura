---
name: ddd-impacto-bdd
description: Analiza el impacto de un cambio en el modelo de dominio (DDD) o en las reglas de negocio de AsambleaSegura y lo propaga a los requisitos, los escenarios Gherkin y la RTM con cambios mínimos. Úsala cuando cambie un término del lenguaje ubicuo, un agregado, un umbral legal o el alcance, y haya que actualizar las especificaciones sin reescribirlas.
---

# Skill: impacto de cambios de dominio en BDD

## Cuándo usarla
Cuando el equipo cambie un término del Lenguaje Ubicuo, un agregado, un umbral normativo o el alcance. No la uses para redactar requisitos desde cero.

## Procedimiento
1. **Delimitar el cambio.** Escribe en una línea qué cambia y por qué (con la fuente normativa si aplica).
2. **Escanear el impacto.** Ejecuta, con cada término afectado:
   `python3 skills/ddd-impacto-bdd/impact_scan.py "<término>" ["<otro término>"]`
   El informe lista coincidencias en el dominio, los requisitos, los escenarios (con sus etiquetas) y la RTM.
3. **Proponer el diff mínimo.** Edita solo lo listado, en este orden: `02-dominio-ddd.md` → `sdd/requisitos.md` → `features/*.feature`. Conserva los nombres de escenario salvo que el cambio los afecte.
4. **Sincronizar la RTM.** Ejecuta `python3 skills/rtm-auditoria/audit_rtm.py --regen` y luego `--check`.
5. **Registrar** el cambio y su validación en `prompt-logbook.md`.

## Reglas (anti-alucinación)
- **No inventes normas.** Todo umbral, plazo o artículo debe tener una fuente citada; si no la hay, márcalo como ambigüedad (A-xx) en `sdd/requisitos.md` y no lo conviertas en regla.
- **Todo hallazgo lleva cita.** Un escenario que mencione un "hallazgo" debe incluir la cita del artículo o de la regla propia.
- **Usa el glosario.** Si necesitas un término nuevo, agrégalo primero a `02-dominio-ddd.md`.
- **No cambies lo que no se ve afectado.** Si el escáner no lo lista, no lo toques.
- Las reglas extraídas del reglamento quedan "pendientes de confirmación" hasta que un humano las apruebe.

## Salida esperada
Un resumen con: términos cambiados, archivos y escenarios modificados, requisitos afectados y el resultado de `--check`.

## Validación
Ver `docs/specs/evidencia/impacto-segunda-convocatoria.txt` (ejecución real) y el informe de correcciones en `docs/specs/prompt-logbook.md`.
