# Contexto y alcance

**AsambleaSegura** · versión 0.1.0 · 2026-11-30

## El problema

En Colombia, casi todas las decisiones importantes de un conjunto o un edificio se toman en la asamblea de copropietarios: el presupuesto, las cuotas extraordinarias, las obras, los cambios al reglamento, la elección del consejo. La Ley 675 de 2001 pone condiciones a esas decisiones. Dice cómo se convoca, cuántos coeficientes deben estar presentes, qué mayoría hace falta y qué debe contener el acta.

Si algo de eso falla, la decisión se puede caer. El artículo 45 dice que las decisiones tomadas sin el quórum o las mayorías exigidas son "absolutamente nulas". El artículo 49 permite que el administrador, el revisor fiscal o cualquier propietario impugne lo que no se ajuste a la ley o al reglamento de la propiedad horizontal. Y como [la ley no creó un organismo que vigile al administrador](https://www.gerencie.com/quien-vigila-a-los-administradores-de-propiedad-horizontal.html), quien responde como representante legal es él.

Un ejemplo: se aprueba una cuota extraordinaria sin la mayoría que tocaba, se cobra, se contrata la obra, y meses después alguien impugna. Hay que repetir la asamblea y el administrador queda en una posición incómoda. Evitar ese tipo de situación es lo que justifica el proyecto.

## Lo que proponemos

Una herramienta que revise la asamblea antes y después de hacerla, y que lo haga contra dos cosas: la ley y el reglamento propio de cada copropiedad. Antes, revisa la convocatoria. Después, revisa el quórum, las mayorías de cada decisión y el acta, y entrega un informe que dice qué decisiones están bien, cuáles se podrían impugnar y cuáles serían nulas, siempre con el artículo que lo respalda.

La idea central del diseño es separar lo exacto de lo abierto. Las reglas de la ley son precisas (más de la mitad de los coeficientes, 70 % para ciertas decisiones, 15 días de antelación), así que las evalúa un **motor determinista** y no un modelo de lenguaje. La IA generativa entra donde el texto es libre: leer el reglamento, extraer sus reglas con la cita, explicar los hallazgos y responder preguntas. Y ninguna regla que salga del reglamento se aplica hasta que una persona la confirme.

## Lo que no hace

- No conduce la votación en vivo. Para eso ya hay varias plataformas (ver `01-evidencia-inexistencia.md`).
- No reemplaza a un abogado. Da apoyo con fundamento, no concepto jurídico.
- No redacta ni presenta impugnaciones.

## Alcance de esta entrega

Esta entrega es de especificación: delimitar el problema, modelar el dominio, escribir los requisitos con sus pruebas de aceptación y dejar las dos skills que nos permiten cambiar el alcance sin rehacer todo. El código, el despliegue y las mediciones reales de rendimiento vienen en las siguientes entregas.

## Arquitectura propuesta

Seguimos una arquitectura hexagonal (ver `diagrams/arquitectura.mmd`):

- El **dominio** contiene el motor de reglas: quórum, mayorías, convocatoria y acta.
- Una **API REST** y un **servidor MCP** exponen las mismas herramientas.
- Un **agente en el servidor** orquesta el flujo: extrae las reglas, ejecuta el motor y explica el resultado.
- El **RAG** consulta la ley y el reglamento, con PostgreSQL y pgvector.
- El **modelo de lenguaje** se conecta mediante un adaptador intercambiable, y si el proveedor falla, el motor sigue funcionando.

## Lo que aporta el equipo

### Diferenciales

Las herramientas que revisamos (`01-evidencia-inexistencia.md`) resuelven la **operación** de la asamblea: convocar, votar, calcular quórum y generar el acta. AsambleaSegura no compite ahí; se ubica en lo que ninguna documenta: la **auditoría de validez** de las decisiones contra la ley y el reglamento propio. Nuestros diferenciales son:

- **Veredicto con fundamento, no solo cálculo.** Donde la calculadora de Gerencie o asamblea.online entregan un número de quórum, nosotros emitimos un veredicto por decisión (válida, impugnable o nula) y cada hallazgo cita el artículo que lo respalda (brechas B-03 y B-04).
- **Lee el reglamento propio de cada copropiedad.** Ningún competidor revisado extrae las reglas del reglamento interno; a lo sumo lo guardan como documento adjunto. Nosotros las extraemos con su cita y no las aplicamos hasta que una persona las confirma (B-01, RF-02).
- **Frontera determinista / generativa explícita.** Las reglas numéricas de la Ley 675 (mitad más uno, 70 %, 15 días) las decide un motor determinista, nunca el LLM. La IA generativa solo actúa donde el texto es libre: leer el reglamento, explicar y consultar. Esto evita que un modelo se equivoque en la aritmética de coeficientes, que es justo lo que determina la nulidad.
- **Trazabilidad normativa.** Cada informe registra la versión de la ley, del reglamento y de las reglas usadas (RF-10), de modo que un veredicto es reproducible y defendible ante una impugnación.

### Público objetivo

- **Administradores de propiedad horizontal**, que son los representantes legales y quienes responden si una decisión se cae por falta de quórum o mayoría.
- **Consejos de administración y revisores fiscales**, que vigilan la gestión y pueden impugnar (art. 49).
- **Copropietarios** que quieran verificar si una decisión que los afecta se adoptó conforme a la ley y al reglamento.

El foco inicial son copropiedades residenciales en Colombia de hasta ~1.000 unidades (la condición de carga de referencia de los NFRs).

### Funcionalidades adicionales previstas

Fuera del alcance de la v0.1.0 (especificación), pero contempladas en el diseño para las siguientes entregas:

- Asistente de consulta en lenguaje natural sobre ley y reglamento, con citas y abstención cuando no hay fundamento (RF-09).
- Exposición de las mismas capacidades vía **API REST** y **servidor MCP**, para integrarlas con el software de administración que ya use la copropiedad.
- Soporte a la sentencia C-522 de 2002 ("una unidad, un voto" en ciertas decisiones de vivienda), hoy marcado como A-05 fuera de alcance.

## Dudas que quedan abiertas

Están en `sdd/requisitos.md`, sección 4.
