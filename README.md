# AsambleaSegura (nombre provisional) · Entrega 1 · v0.1.0

Pre-auditoría de validez y riesgo de impugnación de asambleas de copropiedad en Colombia (Ley 675 de 2001 y reglamento propio).

**Grupo:** [Grupo XX] · **Integrantes:** [nombres completos y correos institucionales]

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

## Verificar la consistencia (solo requiere Python 3)

```bash
python3 skills/rtm-auditoria/audit_rtm.py --check
python3 skills/ddd-impacto-bdd/impact_scan.py "segunda convocatoria"
```

## Estado
- [x] Evidencia de inexistencia · [x] DDD · [x] Requisitos y NFRs · [x] Gherkin (35 escenarios) · [x] RTM · [x] 2 skills validadas · [x] Bitácora y hallazgos
- [ ] Datos del equipo · [ ] Evidencia de la consulta al docente · [ ] Verificación de la ley contra el texto oficial · [ ] PDF `grupo-X-e1.pdf` · [ ] Tag `v0.1.0`
