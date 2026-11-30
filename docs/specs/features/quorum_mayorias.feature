# language: es
Característica: Verificación de quórum y mayorías
  Como administrador o revisor fiscal
  Quiero saber si una decisión alcanzó el quórum y la mayoría exigidos
  Para no tomar ni ejecutar decisiones que luego se declaren nulas

  Antecedentes:
    Dado una copropiedad cuyos coeficientes suman 100 %

  @RF-04
  Escenario: Quórum alcanzado en primera convocatoria con más de la mitad de los coeficientes
    Dado que asisten propietarios que representan el 55 % de los coeficientes
    Cuando se verifica el quórum de la primera convocatoria
    Entonces el quórum es "válido"
    Y el hallazgo cita "Ley 675 de 2001, art. 45"

  @RF-04
  Escenario: Quórum insuficiente en primera convocatoria
    Dado que la primera convocatoria es el martes "2027-04-13"
    Y asisten propietarios que representan el 48 % de los coeficientes
    Cuando se verifica el quórum de la primera convocatoria
    Entonces el quórum es "insuficiente"
    Y la segunda convocatoria corresponde al viernes "2027-04-16" a las 20:00
    Y el hallazgo cita "Ley 675 de 2001, art. 41"

  @RF-04
  Escenario: Segunda convocatoria sesiona con cualquier porcentaje de coeficientes
    Dado una reunión de segunda convocatoria
    Y asisten 12 propietarios que representan el 18 % de los coeficientes
    Cuando se verifica el quórum de la segunda convocatoria
    Entonces el quórum es "válido" por tratarse de un número plural de propietarios
    Y el hallazgo cita "Ley 675 de 2001, art. 41"

  @RF-05
  Escenario: Decisión ordinaria aprobada con la mitad más uno de los coeficientes representados
    Dado que están representados el 60 % de los coeficientes
    Y la decisión recibe votos a favor que suman el 31 % de los coeficientes totales
    Cuando se verifica la mayoría de la decisión
    Entonces la decisión es "aprobada" porque obtuvo el 51,67 % de los coeficientes representados

  @RF-05
  Escenario: Decisión ordinaria no aprobada por no alcanzar la mitad más uno de los representados
    Dado que están representados el 60 % de los coeficientes
    Y la decisión recibe votos a favor que suman el 29 % de los coeficientes totales
    Cuando se verifica la mayoría de la decisión
    Entonces la decisión es "no aprobada" porque obtuvo el 48,33 % de los coeficientes representados

  @RF-05
  Escenario: Decisión de mayoría calificada sin alcanzar el 70 % de los coeficientes
    Dado una decisión de "reforma al reglamento" que exige mayoría calificada
    Y la decisión recibe votos a favor que suman el 68 % de los coeficientes totales
    Cuando se verifica la mayoría de la decisión
    Entonces la decisión es "no aprobada"
    Y el hallazgo cita "Ley 675 de 2001, art. 46, numeral 5"

  @RF-05
  Escenario: Decisión de mayoría calificada adoptada en reunión no presencial
    Dado una decisión de "reforma al reglamento" que exige mayoría calificada
    Y la reunión se realizó en modalidad no presencial
    Y la decisión recibe votos a favor que suman el 75 % de los coeficientes totales
    Cuando se verifica la mayoría de la decisión
    Entonces la decisión es "inválida" a pesar de alcanzar el porcentaje
    Y el hallazgo cita "Ley 675 de 2001, art. 46, parágrafo"

  @RF-05
  Escenario: Mayoría exigida por el reglamento superior al 70 %
    Dado una regla propia confirmada que exige el 85 % de los coeficientes para aprobar el presupuesto
    Cuando se determina la mayoría exigida para el presupuesto
    Entonces se aplica el 70 % como mayoría exigida
    Y se emite una advertencia porque la mayoría superior del reglamento se entiende por no escrita
    Y el hallazgo cita "Ley 675 de 2001, art. 45"

  @RF-05 @RF-07
  Escenario: Decisión adoptada en contravención de quórum o mayoría es nula
    Dado una reunión de primera convocatoria con asistencia del 45 % de los coeficientes
    Y se adoptó una decisión ordinaria
    Cuando se emite el informe de auditoría
    Entonces el veredicto de la decisión es "nula"
    Y el hallazgo cita "Ley 675 de 2001, art. 45"
