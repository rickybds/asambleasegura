# Contexto y alcance

**AsambleaSegura** (nombre provisional) · versión 0.1.0 · 2026-11-30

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

## Consulta al docente

Le preguntamos al docente si podíamos tomar un problema donde ya existen soluciones parciales, siempre que documentáramos qué funciones no cubren. Según nos contó el equipo, respondió que no había inconveniente y que podíamos desarrollar la idea con nuestros propios aportes.

> **Pendiente:** adjuntar la evidencia (captura o correo con fecha) en `docs/specs/evidencia/`.

## Lo que aporta el equipo

> **Pendiente:** diferenciales, público objetivo y funcionalidades adicionales que definamos entre los tres.

## Dudas que quedan abiertas

Están en `sdd/requisitos.md`, sección 4.
