# language: es
Característica: Requisitos no funcionales cuantitativos
  Como equipo de ingeniería
  Quiero criterios medibles de rendimiento, disponibilidad y tolerancia a fallos
  Para verificar la calidad del sistema con pruebas objetivas

  @NFR-01
  Escenario: Latencia del motor determinista de quórum y mayorías
    Dado una copropiedad de 1000 unidades
    Cuando se envían 50 solicitudes por segundo durante 10 minutos
    Entonces el percentil 95 de latencia es menor o igual a 300 ms
    Y el percentil 99 de latencia es menor o igual a 800 ms
    Y la tasa de error es menor al 0,1 %

  @NFR-02
  Escenario: Latencia de la auditoría completa determinista
    Dado una copropiedad de 1000 unidades
    Cuando se envían 20 auditorías por segundo durante 10 minutos
    Entonces el percentil 95 de latencia es menor o igual a 1500 ms
    Y el percentil 99 de latencia es menor o igual a 3000 ms

  @NFR-03
  Escenario: Latencia de la consulta con RAG y modelo de lenguaje
    Dado la base de conocimiento cargada con la ley y un reglamento
    Cuando se envían 5 consultas por segundo durante 10 minutos
    Entonces el percentil 95 de latencia es menor o igual a 8 s
    Y el percentil 99 de latencia es menor o igual a 15 s

  @NFR-04
  Escenario: Throughput sostenido en los endpoints deterministas
    Dado el sistema en operación normal
    Cuando se mantienen 50 solicitudes por segundo durante 30 minutos
    Entonces el sistema sostiene al menos 50 RPS
    Y el percentil 95 de latencia no empeora más del 20 % entre el primer y el último minuto

  @NFR-05
  Escenario: Disponibilidad mensual
    Dado un mes calendario de operación monitoreado con una sonda sintética
    Cuando se calcula la disponibilidad del mes
    Entonces la disponibilidad es mayor o igual al 99,5 %

  @NFR-06
  Escenario: Falla del proveedor de modelo de lenguaje
    Dado que el proveedor del modelo de lenguaje deja de responder
    Cuando se envían solicitudes a los endpoints deterministas y de consulta
    Entonces los endpoints deterministas responden correctamente en el 100 % de los casos
    Y la consulta responde en modo degradado en 2 s o menos
    Y la base de datos se recupera en 30 minutos o menos con una pérdida de datos de 5 minutos o menos

  @NFR-07
  Escenario: Exactitud frente a los casos de oro
    Dado una suite de al menos 50 casos de quórum y mayorías validados por un abogado
    Cuando se ejecuta la suite de regresión
    Entonces el 100 % de los casos coincide con el resultado esperado

  @NFR-08
  Escenario: Ningún dato personal llega al modelo de lenguaje
    Dado solicitudes de prueba que incluyen nombres, documentos y correos de propietarios
    Cuando se inspeccionan los mensajes enviados al modelo de lenguaje
    Entonces se detectan 0 datos personales en el 100 % de los mensajes inspeccionados
