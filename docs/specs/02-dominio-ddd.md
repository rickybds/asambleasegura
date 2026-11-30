# 02 · Análisis de dominio (DDD)

Las reglas citadas se tomaron del texto de la Ley 675 de 2001 (arts. 39, 41, 42, 45, 46, 47 y 49) consultado en [leyes.co](https://leyes.co/el_regimen_de_propiedad_horizontal/45.htm), un sitio **no oficial** que lo refleja. Antes de la versión final se debe contrastar con el texto de la [Secretaría del Senado](http://www.secretariasenado.gov.co/senado/basedoc/ley_0675_2001.html).

## 1. Bounded Contexts

| Contexto | Tipo | Responsabilidad |
|---|---|---|
| **Auditoría de Validez** | Núcleo (*core*) | Evalúa convocatoria, quórum, mayorías y acta; emite veredictos y riesgo de impugnación |
| **Gobernanza de Asamblea** | Soporte | Modela la asamblea: convocatoria, asistencia, votaciones y acta |
| **Copropiedad** | Soporte | Unidades, propietarios, coeficientes y estado de mora |
| **Conocimiento Normativo** | Soporte | Ley y reglamento versionados, reglas extraídas y citas (la parte RAG) |

Relaciones (ver `diagrams/context-map.mmd`):

- *Copropiedad* → *Gobernanza*: cliente-proveedor (la asamblea usa coeficientes y propietarios).
- *Gobernanza* → *Auditoría*: capa anticorrupción (la auditoría recibe una vista de solo lectura).
- *Conocimiento Normativo* → *Auditoría*: **lenguaje publicado** (reglas y citas con formato estable).

## 2. Lenguaje Ubicuo

| Término | Definición | Fuente |
|---|---|---|
| Copropiedad | Edificio o conjunto sometido al régimen de propiedad horizontal | Ley 675, art. 1 |
| Unidad privada | Bien de dominio particular dentro de la copropiedad | Ley 675 |
| Propietario | Titular de una unidad privada; integra la asamblea | Ley 675, art. 37 |
| Coeficiente de copropiedad | Índice que fija la participación porcentual de cada unidad; determina el voto y las expensas | Ley 675, art. 3 |
| Reglamento | Norma interna de la copropiedad; puede fijar reglas adicionales dentro de los límites de la ley | Ley 675 |
| Administrador | Representante legal de la copropiedad; convoca la asamblea ordinaria | Ley 675, art. 39 |
| Asamblea ordinaria / extraordinaria | Reunión anual obligatoria / reunión por necesidades imprevistas o urgentes | Ley 675, art. 39 |
| Convocatoria | Comunicación a cada propietario, a su última dirección registrada | Ley 675, art. 39 |
| Orden del día | Temas de la reunión; obligatorio en extraordinarias y no presenciales | Ley 675, art. 39 par. 1 |
| Quórum | Coeficientes presentes mínimos para sesionar: más de la mitad | Ley 675, art. 45 |
| Segunda convocatoria | Nueva reunión el tercer día hábil siguiente, 8:00 p. m., que sesiona con cualquier porcentaje | Ley 675, art. 41 |
| Mayoría ordinaria | Mitad más uno de los coeficientes representados en la sesión | Ley 675, art. 45 |
| Mayoría calificada | 70 % de los coeficientes que integran la copropiedad, para las diez decisiones del art. 46 | Ley 675, art. 46 |
| Reunión no presencial | Reunión por comunicación simultánea o sucesiva, con prueba inequívoca | Ley 675, art. 42 |
| Decisión | Asunto sometido a votación en la asamblea | Ley 675 |
| Acta | Documento que registra la reunión; tiene contenido y plazos obligatorios | Ley 675, art. 47 |
| Impugnación | Acción de administrador, revisor fiscal o propietario contra decisiones que no se ajustan a la ley o al reglamento | Ley 675, art. 49 |
| Nulidad | Efecto de decisiones adoptadas en contravención del quórum o las mayorías | Ley 675, art. 45 |
| **Hallazgo** | Incumplimiento o riesgo detectado por la auditoría, con su cita | Propio |
| **Veredicto** | Resultado por decisión: válida, impugnable o nula | Propio |
| **Riesgo de impugnación** | Nivel bajo, medio o alto derivado de los hallazgos | Propio |
| **Regla propia** | Regla extraída del reglamento; no se aplica hasta ser confirmada por un humano | Propio |

## 3. Agregados, entidades y objetos de valor

| Agregado (raíz) | Entidades | Objetos de valor | Invariantes |
|---|---|---|---|
| **Copropiedad** | Unidad privada, Propietario | Coeficiente, Dirección de notificación, Estado de mora | Los coeficientes suman 100 % (tolerancia 0,01); cada unidad pertenece a una sola copropiedad |
| **Reglamento versionado** | Regla propia | Cita normativa, Umbral, Versión | Ningún umbral supera 70 % (salvo extinción); toda regla tiene cita y estado de confirmación |
| **Asamblea** | Convocatoria, Asistente, Votación, Acta | Tipo de asamblea, Modalidad, Quórum, Mayoría | Una votación pertenece a una sola asamblea; el acta referencia las votaciones |
| **Auditoría de validez** | Hallazgo | Veredicto, Nivel de riesgo, Cita normativa, Versión de norma | **Todo hallazgo tiene cita**; una auditoría emitida es inmutable |

Diagramas: `diagrams/context-map.mmd`, `diagrams/aggregates.mmd`, `diagrams/flujo-auditoria.mmd`.

```mermaid
flowchart LR
    COP["Copropiedad<br/>(soporte)"] --> GOB["Gobernanza de Asamblea<br/>(soporte)"]
    GOB -->|"vista de solo lectura (ACL)"| AUD["Auditoría de Validez<br/>(núcleo)"]
    NOR["Conocimiento Normativo<br/>(lenguaje publicado)"] --> AUD
```

```mermaid
classDiagram
    class Copropiedad { +id +nombre }
    class UnidadPrivada { +id +coeficiente +enMora }
    class Asamblea { +tipo +modalidad +fecha }
    class Convocatoria { +fechaEnvio +ordenDelDia }
    class Votacion { +decision +coeficientesAFavor }
    class Acta { +fechaPublicacion +firmas }
    class ReglamentoVersionado { +version }
    class ReglaPropia { +umbral +cita +confirmada }
    class AuditoriaDeValidez { +fecha +versionNorma +riesgo }
    class Hallazgo { +veredicto +cita }
    Copropiedad "1" o-- "*" UnidadPrivada
    Asamblea "1" o-- "1" Convocatoria
    Asamblea "1" o-- "*" Votacion
    Asamblea "1" o-- "0..1" Acta
    ReglamentoVersionado "1" o-- "*" ReglaPropia
    AuditoriaDeValidez "1" o-- "*" Hallazgo
```
