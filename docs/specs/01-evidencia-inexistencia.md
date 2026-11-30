# 01 · Evidencia de inexistencia de soluciones equivalentes

**Fecha de las consultas a páginas:** 2026-11-30 · **Búsquedas web:** realizadas en sesiones previas del proyecto y repetidas en esta.
**Método:** (1) búsquedas web sobre el dominio (ver §1); (2) lectura de la página oficial de cada herramienta encontrada; (3) contraste de lo que **documentan** con las capacidades que define nuestro proyecto.

## 1. Búsquedas realizadas

| # | Consulta (resumida) | Resultado |
|---|---|---|
| 1 | plataforma asambleas virtuales propiedad horizontal Colombia votación quórum coeficientes | Quorbit, Propiedata, asamblea.online, MiCondominio, Zaguan, ConnextData, VotaFácil |
| 2 | inteligencia artificial propiedad horizontal Colombia asistente administrador acta | Edifia, ConnextData, actasdereuniones.ai, SOPHIA Pack |
| 3 | chatbot IA Ley 675 consultas copropietarios administradores | Solo textos de la ley y guías; sin chatbots específicos |
| 4 | software administración conjuntos residenciales Colombia asambleas convocatoria actas | ConjuntosApp, Zaguan, PH Fácil, Trebet, Veci, Vecindapp, Conecta Horizontal |
| 5 | verificar validez decisión asamblea quórum mayoría calificada calculadora | Calculadora de Gerencie; calculadora de Panamá (otro país) |
| 6 | analizar reglamento de propiedad horizontal con IA inconsistencias Ley 675 | Textos de la ley y jurisprudencia; **sin herramientas** |
| 7 | impugnación decisiones asamblea art. 49 herramienta software detectar riesgo | Solo artículos jurídicos; **sin herramientas** |

## 2. Matriz de capacidades (según lo que cada herramienta documenta públicamente)

Leyenda: ✅ lo documenta · ⚠ parcial o poco claro · ➖ no aparece en la página revisada.

| Herramienta | Quórum / votación | Convocatoria | Acta | IA generativa | Lee el reglamento propio | Veredicto de validez / riesgo de impugnación |
|---|---|---|---|---|---|---|
| [Quorbit](https://www.quorbit.co/) | ✅ coeficientes en tiempo real | ⚠ enlaces de acceso a propietarios | ✅ campos del art. 47 | ➖ | ➖ | ⚠ evidencia con hash; sin veredicto |
| [Propiedata](https://www.propiedata.com/) | ✅ quórum, votos y poderes | ⚠ preinscripción | ✅ | ➖ | ➖ | ⚠ afirma proteger ante impugnación mediante trazabilidad |
| [asamblea.online](https://www.asamblea.online/) | ✅ umbral configurable por pregunta | ⚠ crea asamblea y comparte enlace | ✅ con snapshots | ➖ | ⚠ umbral manual | ➖ |
| [Zaguan](https://zaguan.online/) | ✅ | ✅ convocatorias | ✅ firmadas digitalmente | ➖ | ⚠ guarda el reglamento como documento | ➖ |
| [ConnextData](https://connextdata.com/asambleas/) | ✅ | ✅ orden del día y envío | ✅ borrador con IA (aclara que no es asesoría legal) | ✅ solo actas | ➖ | ➖ |
| [Edifia](https://edifia.com.co/) | ⚠ módulo "Asambleas y votaciones" | ➖ | ⚠ "Documentos con IA" | ✅ agente | ➖ | ➖ |
| [Calculadora Gerencie](https://www.gerencie.com/calculadora-quorum-asamblea-propiedad-horizontal.html) | ✅ arts. 37, 39, 41, 45, 46 | ➖ | ⚠ reporte para el acta | ➖ | ⚠ acepta mayorías del reglamento que el usuario digite | ⚠ alertas |

## 3. Brechas que no encontramos cubiertas

Sobre las páginas públicas revisadas, **no encontramos documentadas** estas capacidades, que son el núcleo de AsambleaSegura:

| ID | Brecha | Nuestro requisito |
|---|---|---|
| B-01 | Lectura automática del **reglamento propio** de cada copropiedad, extrayendo reglas con cita y confirmación humana | RF-02 |
| B-02 | Validación **previa** de la convocatoria contra los arts. 39 y 41 (antelación, orden del día, relación de morosos, constancia de segunda convocatoria) | RF-03 |
| B-03 | **Veredicto por decisión** (válida, impugnable, nula) con fundamento normativo y del reglamento | RF-07 |
| B-04 | **Riesgo de impugnación** (art. 49) con plazo estimado | RF-08 |
| B-05 | Consulta en lenguaje natural sobre ley + reglamento con citas, que se abstiene si no hay fundamento | RF-09 |

## 4. Límites de esta evidencia (importante)

- Las páginas comerciales **no prueban** que una función no exista; solo que no la anuncian. Edifia tiene poca información pública y su agente podría cubrir parte de B-05.
- No se probaron demostraciones ni cuentas de ningún producto.
- Las búsquedas son de una fecha concreta; el mercado cambia rápido.
- **Conclusión prudente:** existen soluciones parciales que cubren la **operación** de la asamblea (quórum, voto, acta). No encontramos una que cubra la **auditoría de validez contra ley y reglamento propio**. El docente fue consultado y aceptó esta delimitación (ver `00-contexto-y-alcance.md`, §5).

## 5. Verificaciones pendientes (antes de cerrar la entrega)

- [ ] Solicitar demostración o revisar la documentación de Edifia, ConnextData y Zaguan para confirmar B-01 a B-05.
- [ ] Buscar en GitHub, tiendas de aplicaciones y literatura académica.
- [ ] Adjuntar capturas con fecha de las páginas citadas.
