# language: es
Característica: Acta, riesgo de impugnación y consultas normativas
  Como administrador o revisor fiscal
  Quiero verificar el acta, conocer el riesgo de impugnación y consultar la norma
  Para actuar con fundamento y a tiempo

  @RF-06
  Escenario: Acta con todos los campos del artículo 47 publicada a tiempo
    Dado un acta que indica el tipo de asamblea, la forma de la convocatoria, el orden del día, los asistentes con su unidad y coeficiente, y los votos de cada decisión
    Y el acta está firmada por el presidente y el secretario
    Y se puso a disposición de los propietarios 12 días hábiles después de la reunión
    Cuando se verifica el acta
    Entonces el resultado es "cumple"

  @RF-06
  Escenario: Acta sin los votos emitidos por cada decisión
    Dado un acta que no registra los votos emitidos en las decisiones
    Cuando se verifica el acta
    Entonces el hallazgo es "incumple"
    Y el hallazgo cita "Ley 675 de 2001, art. 47"

  @RF-06
  Escenario: Acta puesta a disposición después de 20 días hábiles
    Dado un acta completa puesta a disposición 25 días hábiles después de la reunión
    Cuando se verifica el acta
    Entonces el hallazgo es "incumple" por exceder el plazo de 20 días hábiles
    Y el hallazgo cita "Ley 675 de 2001, art. 47"

  @RF-11
  Escenario: Reunión no presencial sin prueba inequívoca de las comunicaciones
    Dado una reunión no presencial sin registro del nombre de quien emite cada comunicación, su contenido y la hora
    Cuando se verifica la reunión
    Entonces el hallazgo es "incumple"
    Y el hallazgo cita "Ley 675 de 2001, art. 42, parágrafo"

  @RF-07 @RF-08
  Escenario: Riesgo de impugnación alto por hallazgos graves
    Dado una asamblea realizada el "2027-04-30"
    Y una convocatoria con 10 días calendario de antelación
    Y una decisión de mayoría calificada aprobada con el 68 % de los coeficientes
    Cuando se emite el informe de auditoría
    Entonces el riesgo de impugnación es "alto"
    Y la fecha límite estimada para impugnar es "2027-06-30"

  @RF-10
  Escenario: Informe de auditoría registra las versiones de la norma y del reglamento
    Dado una auditoría ejecutada con la Ley 675 de 2001 consultada el "2026-11-30" y el reglamento versión "2025-01"
    Cuando se emite el informe de auditoría
    Entonces el informe registra la versión de la norma, la versión del reglamento y la versión del conjunto de reglas
    Y el informe no puede modificarse una vez emitido

  @RF-09
  Escenario: Consulta con fundamento normativo responde con citas
    Dado la Ley 675 de 2001 cargada en la base de conocimiento
    Cuando se pregunta "¿Con cuánta antelación se convoca la asamblea ordinaria?"
    Entonces la respuesta indica 15 días calendario
    Y la respuesta cita "Ley 675 de 2001, art. 39"

  @RF-09
  Escenario: Consulta sin fundamento no inventa una respuesta
    Dado una base de conocimiento que no contiene normas sobre intereses de mora
    Cuando se pregunta "¿Qué tasa de interés de mora puede cobrar el conjunto?"
    Entonces la respuesta indica que no hay fundamento suficiente en los documentos cargados
    Y no entrega una cifra
