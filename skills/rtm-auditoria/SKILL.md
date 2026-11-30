---
name: rtm-auditoria
description: Audita la consistencia entre los requisitos (SDD), los escenarios Gherkin y la Matriz de Trazabilidad (RTM) de AsambleaSegura, y regenera rtm.csv. Úsala después de cambiar requisitos o escenarios, o antes de cada entrega, para detectar requisitos sin pruebas, etiquetas huérfanas, hallazgos sin cita y NFRs sin umbral numérico.
---

# Skill: auditoría de consistencia y actualización de la RTM

## Cuándo usarla
Después de editar `sdd/requisitos.md` o `features/*.feature`, y siempre antes de etiquetar una versión.

## Procedimiento
1. **Auditar:** `python3 skills/rtm-auditoria/audit_rtm.py --check`
2. **Interpretar** cada error:
   | Error | Acción |
   |---|---|
   | Requisito sin escenarios | Escribir el escenario o justificar que el requisito se elimina |
   | Etiqueta que no existe | Corregir la etiqueta o añadir el requisito |
   | Escenario sin etiqueta | Etiquetarlo con su requisito |
   | Hallazgo sin cita | Añadir la cita normativa o de la regla propia |
   | NFR sin umbral numérico / latencia sin P95 y P99 | Completar la métrica |
   | RTM desactualizada | Ejecutar `--regen` |
3. **Regenerar** solo si los errores son de sincronización: `python3 skills/rtm-auditoria/audit_rtm.py --regen`. Conserva las columnas manuales `componente` y `estado`.
4. **Repetir `--check`** hasta obtener `RESULTADO: OK`.
5. **Registrar** en `prompt-logbook.md` los errores encontrados y su corrección.

## Reglas (anti-alucinación y anti-regresión)
- La RTM **se deriva** de los requisitos y los escenarios; nunca se edita a mano la columna `escenarios`.
- No elimines un escenario para "hacer pasar" la auditoría; corrige el defecto.
- Si aparece un error que la herramienta no cubre, añade primero una comprobación a `audit_rtm.py`.
- Un requisito nuevo debe aparecer en la tabla de `requisitos.md` y en la RTM antes de darlo por especificado.

## Validación
Ver `docs/specs/evidencia/auditoria-rtm.txt`: la auditoría falló con 20 inconsistencias (RTM sin regenerar y un NFR sin umbral numérico) y pasó tras corregirlas.
