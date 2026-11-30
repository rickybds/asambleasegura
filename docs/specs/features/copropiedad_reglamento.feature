# language: es
Característica: Copropiedad y reglamento propio
  Como administrador
  Quiero registrar mi copropiedad y cargar su reglamento
  Para que la auditoría considere las reglas propias de mi conjunto

  @RF-01
  Escenario: Registro de copropiedad con coeficientes que suman 100 %
    Dado una copropiedad con 3 unidades cuyos coeficientes son 40 %, 35 % y 25 %
    Cuando se registra la copropiedad
    Entonces el registro es "aceptado"

  @RF-01
  Escenario: Rechazo de coeficientes que no suman 100 %
    Dado una copropiedad con 3 unidades cuyos coeficientes son 40 %, 35 % y 20 %
    Cuando se registra la copropiedad
    Entonces el registro es "rechazado"
    Y el mensaje indica que los coeficientes suman 95 % y no 100 %

  @RF-02
  Escenario: Extracción de una regla propia del reglamento con su cita
    Dado un reglamento cuyo artículo 32 exige el 60 % de los coeficientes para aprobar el presupuesto anual
    Cuando el sistema extrae las reglas del reglamento
    Entonces propone la regla "umbral del presupuesto = 60 %"
    Y la regla incluye la cita "Reglamento, art. 32"
    Y la regla queda en estado "pendiente de confirmación"

  @RF-02
  Escenario: Regla ambigua del reglamento no se aplica sin confirmación humana
    Dado un reglamento cuyo artículo 40 exige una "mayoría suficiente" sin indicar un porcentaje
    Cuando el sistema extrae las reglas del reglamento
    Entonces marca la regla como "ambigua"
    Y no la aplica en ninguna auditoría hasta que un humano la confirme

  @RF-02 @RF-07
  Escenario: Elección de un candidato que el reglamento inhabilita por mora
    Dado una regla propia confirmada que prohíbe elegir para el consejo a propietarios en mora
    Y un candidato elegido que estaba en mora a la fecha de la asamblea
    Cuando se emite el informe de auditoría
    Entonces el veredicto de la elección es "impugnable"
    Y el hallazgo cita "Ley 675 de 2001, art. 49" y la regla del reglamento
