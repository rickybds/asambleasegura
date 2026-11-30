# language: es
Característica: Validación de la convocatoria de la asamblea
  Como administrador de una copropiedad
  Quiero auditar la convocatoria antes de enviarla
  Para evitar que las decisiones de la asamblea puedan ser impugnadas

  @RF-03
  Escenario: Convocatoria ordinaria enviada con 15 o más días calendario de antelación
    Dado una asamblea ordinaria programada para el "2027-04-30"
    Y una convocatoria enviada el "2027-04-10" a la última dirección registrada de cada propietario
    Y la convocatoria incluye la relación de propietarios que adeudan expensas
    Cuando se audita la convocatoria
    Entonces el hallazgo de antelación es "cumple" con 20 días calendario
    Y el hallazgo cita "Ley 675 de 2001, art. 39"

  @RF-03
  Escenario: Convocatoria ordinaria enviada con menos de 15 días calendario de antelación
    Dado una asamblea ordinaria programada para el "2027-04-30"
    Y una convocatoria enviada el "2027-04-20"
    Cuando se audita la convocatoria
    Entonces el hallazgo de antelación es "incumple" con 10 días calendario
    Y el hallazgo cita "Ley 675 de 2001, art. 39"

  @RF-03
  Escenario: Convocatoria extraordinaria sin orden del día
    Dado una asamblea extraordinaria
    Y una convocatoria que no incluye el orden del día
    Cuando se audita la convocatoria
    Entonces el hallazgo es "incumple" porque no se pueden tomar decisiones sobre temas no previstos
    Y el hallazgo cita "Ley 675 de 2001, art. 39, parágrafo 1"

  @RF-03
  Escenario: Convocatoria sin relación de propietarios morosos
    Dado una copropiedad con dos propietarios que adeudan expensas comunes
    Y una convocatoria que no incluye la relación de morosos
    Cuando se audita la convocatoria
    Entonces el hallazgo es "incumple"
    Y el hallazgo cita "Ley 675 de 2001, art. 39, parágrafo 2"

  @RF-03
  Escenario: Convocatoria sin constancia de la segunda convocatoria
    Dado una convocatoria que no deja constancia de la reunión de segunda convocatoria
    Cuando se audita la convocatoria
    Entonces el hallazgo es "incumple"
    Y el hallazgo cita "Ley 675 de 2001, art. 41"
