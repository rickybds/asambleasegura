# Bitácora de prompt engineering y skills

Aquí dejo lo que realmente pasó cuando usamos IA para definir el problema, el dominio y las especificaciones. Cada entrada dice qué técnica usé, el prompt inicial, la respuesta, qué falló y cómo lo refiné.

**Autor de las entradas E-01 a E-05:** Sebastián Morales.

## 1. Herramientas y configuración

| Elemento | Detalle |
|---|---|
| Asistente | **Kiro**, un asistente de IA integrado al editor. El modelo lo elige la propia herramienta |
| Qué puede hacer | Buscar en la web, leer páginas, leer y escribir archivos del repositorio y ejecutar scripts locales |
| Skill 1 | `skills/ddd-impacto-bdd/`: mide el impacto de un cambio de dominio en requisitos y escenarios |
| Skill 2 | `skills/rtm-auditoria/`: audita la consistencia de la matriz de trazabilidad y la regenera |
| Otras IA del equipo | **Pendiente:** cada integrante agrega aquí las que haya usado, con sus prompts |

Las skills funcionan así: cada una tiene un `SKILL.md` con las instrucciones y un script en Python que hace la comprobación. Lo importante es que la verificación no dependa del criterio del modelo. `audit_rtm.py --check` termina con código 1 si encuentra inconsistencias.

## 2. Entradas

Resumen de técnicas por entrada:

| Entrada | Técnica(s) de prompt engineering |
|---|---|
| E-01 | Tool Use / Grounding + Role Prompting con restricciones |
| E-02 | Tool Use / Grounding |
| E-03 | Tool Use / Grounding + Chain-of-Thought |
| E-04 | Spec-Driven Prompting + Few-Shot |
| E-05 | Spec-Driven Prompting |

### E-01 · Elegir el problema
- **Técnica:** *Tool Use / Grounding* + *Role Prompting con restricciones* — búsqueda web filtrada por la rúbrica (problema colombiano, sin solución pública equivalente), pidiendo que descarte las ideas que ya tienen competidores.
- **Prompt inicial:** le pedí opciones de ideas para compartirlas con el equipo.
- **Respuesta:** descartó cuatro ideas porque ya tienen competidores (generadores de tutelas con IA, análisis de licitaciones del SECOP, recobro de incapacidades y cumplimiento SAGRILAFT) y dejó tres candidatas: ICA en varios municipios, asambleas de copropiedad y protección de datos.
- **Qué falló:** hizo una sola búsqueda por idea. Eso alcanza para descartar, pero no para afirmar que algo no existe.
- **Cómo lo refiné:** pedí "la mejor opción fácil y chévere de trabajar" y recomendó las asambleas de copropiedad.

### E-02 · Verificar la idea elegida
- **Técnica:** *Tool Use / Grounding* — contrastar cada afirmación del asistente con la evidencia directa (la página oficial de cada producto) para verificar y corregir alucinaciones.
- **Prompt inicial:** le avisé que al equipo le había gustado la opción de asambleas y le pedí avanzar.
- **Respuesta:** hizo siete búsquedas y leyó las páginas de Quorbit, Propiedata, asamblea.online, Zaguan, ConnextData, Edifia y la calculadora de Gerencie.
- **Qué falló:** antes había dicho que no veía ningún verificador de quórum y mayorías. Era falso. Hay al menos siete productos que cubren quórum, votación y acta, y uno que usa IA para las actas.
- **Cómo lo refiné:** el asistente se corrigió y propuso un nicho que no encontramos cubierto: auditar la validez de la asamblea contra la ley y el reglamento propio. El resultado está en `01-evidencia-inexistencia.md`.

### E-03 · Sacar las reglas de negocio de la Ley 675
- **Técnica:** *Tool Use / Grounding* + *Chain-of-Thought* — leer el articulado de la Ley 675 y razonar artículo por artículo para extraer umbrales y plazos, contrastándolos con una fuente secundaria (Gerencie).
- **Prompt:** leer los artículos 39, 41, 42, 45, 46, 47 y 49 para fijar umbrales, plazos y contenido del acta.
- **Qué falló:** la página de la Secretaría del Senado no respondió a tiempo y tuve que usar un espejo no oficial (leyes.co). Lo dejé escrito como riesgo y como tarea pendiente.
- **Qué aportó leer el texto original:** la antelación de 15 días calendario y la relación de morosos (art. 39), la segunda convocatoria al tercer día hábil a las 8:00 p. m. (art. 41), que las mayorías más altas del reglamento "se entienden por no escritas" (art. 45) y que ciertas decisiones no se pueden tomar en reuniones no presenciales (art. 46).
- **Ambigüedades que encontré:** quedaron como A-01 a A-05 en `sdd/requisitos.md`.

### E-04 · Escribir los requisitos y los escenarios Gherkin
- **Técnica:** *Spec-Driven Prompting* + *Few-Shot* — desarrollo guiado por especificaciones con trazabilidad, dando el formato objetivo como plantilla de salida: requisitos con ID y fuente, Gherkin en español, un escenario por regla, una cita del artículo en cada hallazgo, NFRs con P95 y P99, y etiquetas `@RF-xx` y `@NFR-xx`.
- **Respuesta:** 11 requisitos funcionales, 8 NFRs y 35 escenarios.
- **Qué falló:** al correr `audit_rtm.py` apareció que el escenario de NFR-08 no tenía el umbral numérico, y que la RTM inicial no estaba sincronizada.
- **Cómo lo refiné:** corregí el escenario ("0 datos personales en el 100 % de los mensajes"), regeneré la RTM y la auditoría pasó. La salida está en `evidencia/auditoria-rtm.txt`.

### E-05 · Diseñar y probar las dos skills
- **Técnica:** *Spec-Driven Prompting* — instrucciones estructuradas en un `SKILL.md` más un script determinista que verifica el resultado, para que la validación no dependa del criterio del modelo.
- **`impact_scan.py`:** con el término "segunda convocatoria" encontró 2 requisitos (RF-03 y RF-04) y 3 escenarios (`evidencia/impacto-segunda-convocatoria.txt`).
- **`audit_rtm.py`:** falló con 20 inconsistencias antes de corregir y pasó después.

## 3. Correcciones de alucinaciones, ambigüedades y regresiones

| # | Qué pasó | Cómo lo detecté | Qué hice |
|---|---|---|---|
| 1 | El asistente afirmó que no existía un verificador de quórum y mayorías | Busqué más y leí las páginas de los productos | Retiramos la afirmación, documentamos a los competidores y redefinimos el nicho |
| 2 | El escenario de NFR-08 no tenía umbral numérico | `audit_rtm.py --check` | Lo reescribí con "0 datos personales en el 100 % de los mensajes" |
| 3 | La RTM no coincidía con los escenarios | `audit_rtm.py --check` | `audit_rtm.py --regen` |
| 4 | La fuente legal no era la oficial | Falló la página del Senado | Lo declaré en `02-dominio-ddd.md` y quedó pendiente verificar |
| 5 | El plazo de dos meses para impugnar venía de una fuente secundaria | El artículo 49 no lo menciona | Lo marqué como A-04, pendiente de verificar |

Las salidas reales están en `docs/specs/evidencia/`.

## 4. Pendiente

- [ ] Cada integrante agrega las IA y los prompts que usó de verdad.
- [ ] Reemplazar las fechas aproximadas de E-01 a E-03 por las fechas reales.
