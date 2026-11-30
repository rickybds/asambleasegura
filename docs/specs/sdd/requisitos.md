# Especificación de requisitos (SDD)

Cada requisito tiene un ID, una fuente y criterios de aceptación en Gherkin (`../features/*.feature`), enlazados por etiqueta (`@RF-xx`, `@NFR-xx`) y por la matriz `../rtm.csv`.

## 1. Requisitos funcionales

| ID | Requisito | Contexto | Fuente | Prioridad |
|---|---|---|---|---|
| RF-01 | El sistema deberá registrar una copropiedad con sus unidades, coeficientes, dirección de notificación y estado de mora, y rechazar coeficientes cuya suma no sea 100 % (tolerancia 0,01). | Copropiedad | Ley 675 art. 3 | Alta |
| RF-02 | El sistema deberá extraer del reglamento cargado las reglas propias (umbrales, convocatoria, elegibilidad), cada una con su cita, y **no aplicarlas** hasta que un humano las confirme. | Conocimiento Normativo | Ley 675 arts. 45 y 49 | Alta |
| RF-03 | El sistema deberá validar la convocatoria: antelación mínima de 15 días calendario para la ordinaria, orden del día en extraordinarias y no presenciales, relación de propietarios morosos y constancia de la segunda convocatoria. | Auditoría | Ley 675 arts. 39 y 41 | Alta |
| RF-04 | El sistema deberá verificar el quórum por coeficientes (más de la mitad en primera convocatoria; cualquier porcentaje con número plural de propietarios en segunda) y calcular la fecha de la segunda convocatoria. | Auditoría | Ley 675 arts. 41 y 45 | Alta |
| RF-05 | El sistema deberá determinar la mayoría exigida por decisión (ordinaria, calificada del 70 % para las diez decisiones del art. 46, o mayor del reglamento con tope del 70 %) y verificar si se alcanzó, incluida la prohibición de adoptar decisiones del art. 46 en reuniones no presenciales. | Auditoría | Ley 675 arts. 45 y 46 | Alta |
| RF-06 | El sistema deberá verificar que el acta contenga los campos del art. 47 y que se haya puesto a disposición en un máximo de 20 días hábiles. | Auditoría | Ley 675 art. 47 | Alta |
| RF-07 | El sistema deberá emitir un informe con el veredicto por decisión (válida, impugnable o nula), con la cita de cada hallazgo. | Auditoría | Ley 675 arts. 45 y 49 | Alta |
| RF-08 | El sistema deberá estimar el riesgo de impugnación (bajo, medio, alto) a partir de reglas deterministas y calcular la fecha límite de dos meses. | Auditoría | Ley 675 art. 49 | Media |
| RF-09 | El sistema deberá responder consultas sobre la ley y el reglamento **con citas** y abstenerse cuando no encuentre fundamento. | Conocimiento Normativo | — | Media |
| RF-10 | El sistema deberá registrar, en cada informe, las versiones de la norma, del reglamento y de las reglas usadas. | Auditoría | — | Media |
| RF-11 | El sistema deberá verificar, en reuniones no presenciales, que exista prueba inequívoca (nombre, contenido, hora y copia de la convocatoria). | Auditoría | Ley 675 art. 42 | Media |

## 2. Requisitos no funcionales (cuantitativos)

Los valores son **objetivos de diseño** y se medirán en las próximas entregas. Condición de referencia: copropiedad de hasta 1.000 unidades.

| ID | Atributo | Métrica | Umbral | Condición de carga | Medición |
|---|---|---|---|---|---|
| NFR-01 | Latencia (motor determinista de quórum y mayorías) | P95 / P99 | ≤ 300 ms / ≤ 800 ms | 50 RPS durante 10 min | Prueba de carga (k6) |
| NFR-02 | Latencia (auditoría completa determinista) | P95 / P99 | ≤ 1.500 ms / ≤ 3.000 ms | 20 RPS durante 10 min | Prueba de carga (k6) |
| NFR-03 | Latencia (consulta RAG con LLM) | P95 / P99 | ≤ 8 s / ≤ 15 s | 5 RPS durante 10 min | Prueba de carga (k6) |
| NFR-04 | Throughput | RPS sostenidos | ≥ 50 RPS en endpoints deterministas, sin que el P95 empeore más del 20 % | 30 min continuos | Prueba de resistencia |
| NFR-05 | Disponibilidad | % mensual | ≥ 99,5 % (≈ 3,65 h de indisponibilidad al mes) | Mes calendario | Monitor sintético |
| NFR-06 | Tolerancia a fallos | Continuidad y degradación | Si el proveedor de LLM falla, los endpoints deterministas responden al 100 % y el RAG responde degradado en ≤ 2 s; RTO ≤ 30 min y RPO ≤ 5 min de la base de datos | Falla inyectada del LLM | Prueba de caos |
| NFR-07 | Exactitud | Coincidencia con casos de oro | 100 % en ≥ 50 casos de quórum y mayorías validados por un abogado | Suite de regresión | Pruebas automáticas |
| NFR-08 | Privacidad (Ley 1581) | Datos personales enviados al LLM | 0 en el 100 % de las solicitudes de prueba | Auditoría de tráfico | Revisión automática de *prompts* |

## 3. Decisiones de diseño relevantes

- **Reglas legales deterministas; IA solo en lenguaje abierto.** El veredicto sobre quórum y mayorías nunca lo decide un LLM.
- **Humano en el circuito** para toda regla extraída del reglamento.
- **Todo hallazgo lleva cita**; sin cita no se emite.

## 4. Supuestos y ambigüedades abiertas

| ID | Ambigüedad | Estado |
|---|---|---|
| A-01 | ¿Una reunión **mixta** cuenta como "no presencial" para la prohibición del art. 46? | Abierta; consultar a un abogado |
| A-02 | "Días hábiles": ¿incluyen los sábados? ¿Qué calendario de festivos se usa? | Supuesto: lunes a viernes y festivos de Colombia |
| A-03 | Cuando el reglamento exige un porcentaje mayor, ¿se calcula sobre los coeficientes totales o sobre los representados? | Abierta |
| A-04 | El plazo de dos meses para impugnar viene de una fuente secundaria ([Gerencie](https://www.gerencie.com/impugnacion-de-las-decisiones-de-la-asamblea-de-copropietarios.html)); falta contrastar con el Código General del Proceso | Pendiente de verificación |
| A-05 | En copropiedades de vivienda, la sentencia C-522 de 2002 aplica "una unidad, un voto" a decisiones sin contenido económico | **Fuera del alcance de v0.1.0**; se considerará en la siguiente versión |
