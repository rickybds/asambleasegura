## 6. Limitaciones de la IA, Hallazgos y Lecciones Aprendidas

> Redacción del Rol C con evidencia del contexto Conocimiento Normativo. Los demás roles agregan sus hallazgos.

### 6.1 Limitaciones observadas, con evidencia

**Pérdida o ausencia de contexto.** El asistente empezó a generar código sin conocer la guía de reparto del equipo y eligió `infrastructure/` cuando la guía pide `adapters/llm` y `adapters/rag` (R-11). Incluso después de corregirlo, organizó el código por contexto y no por capas como pide la guía, con nombres propios en lugar de `LLMProvider` y `FakeLLM`; solo una segunda auditoría contra la guía, la RTM y los `.feature` lo detectó (R-12). Además, la fecha del enunciado oficial (7 de diciembre) no coincide con la que maneja el equipo (8 de diciembre). La IA solo trabaja con el contexto que encuentra, y los acuerdos del equipo que no están en el repositorio hay que dárselos de forma explícita.

**Ruptura de reglas de diseño.** El dominio quedó limpio, y así lo verifica la skill `auditoria-hexagonal`. Sin embargo, la primera versión del endpoint de extracción aceptaba rutas arbitrarias (R-08), un problema de seguridad que ninguna regla de arquitectura habría detectado. Y el renombre de carpetas dejó a la propia herramienta de control con un **falso «OK»** (R-07): las garantías automáticas también se pueden romper en silencio.

**Errores de integración.** No hubo integración con el código de los demás roles porque al cierre de esta sección no existía en `entregable-2`. Para poder avanzar se definieron contratos provisionales: el esquema SQL `conocimiento.*`, el DTO `ReglaAplicable` v1 y el router FastAPI. Esos contratos **son el riesgo de integración principal** (P-06 a P-08). La integración con PostgreSQL 16 + pgvector sí se ejecutó de verdad (2 de 2 pruebas), pero en una instancia local y no en el `docker-compose` del equipo.

**Pruebas engañosas.** Que las 59 pruebas iniciales pasaran a la primera no probaba nada. Se desactivaron siete garantías una por una y la suite falló en las siete (`rol-c-mutaciones-pruebas.txt`). La prueba que más enseñó fue una que **debía fallar y pasaba en el diseño**: al escribir el caso de inyección del art. 55 se vio que una cita literal a la oración maliciosa superaba la verificación (R-02). También hubo una prueba débil en su primera redacción, con una aserción que admitía ambos resultados, y se reescribió con una aserción estricta antes de ejecutarla.

**Defectos intermitentes que una sola ejecución no muestra.** El bloqueo de consultas por el delimitador aleatorio (R-04) solo aparecía 8 veces de cada 100. Lo destapó una skill con un detector independiente, y solo se confirmó al repetir la verificación 100 veces antes y después de la corrección.

**Límites de lo que se puede afirmar.** No se midió NFR-03 (latencia P95/P99 con un proveedor real) y el adaptador de Gemini no se ejecutó contra el servicio. NFR-06 está verificado solo con dobles: una primera llamada que se cuelga espera el timeout de 7 s antes de degradar (P-02). NFR-08 está probado en casos de prueba, pero un nombre sin tratamiento ni lista previa no se detecta (P-09). Por eso estos requisitos se declaran **pendientes de validación** y no cumplidos.

### 6.2 Diferencias entre lo diseñado y lo generado

| Diseño (Entrega 1) | Implementado (Rol C) | Motivo |
|---|---|---|
| RAG sobre PostgreSQL + pgvector | Igual, más un repositorio en memoria para pruebas y la demo | Probar sin infraestructura |
| Modelo de embeddings | Embeddings locales por hashing (256 dimensiones) | Reproducibilidad, costo cero y no enviar datos; calidad semántica menor (P-04) |
| "El agente extrae las reglas" | Casos de uso deterministas que llaman al LLM solo para proponer reglas; todo lo demás lo valida el código | La frontera determinista/generativa de la Entrega 1 |
| Ningún umbral > 70 % | Se extrae, pero se marca para revisión humana citando el art. 45; no se descarta | La decisión jurídica es humana |
| Respuesta con citas (RF-09) | Con la heurística de la demo, la pregunta por la antelación devuelve el reglamento (20 días) y no la ley (15 días) | La recuperación prioriza un fragmento; falta presentar ley y reglamento juntos (P-10) |

### 6.3 Partes más difíciles

1. **Que una cita sea verificable y no solo plausible.** Exigir texto literal resolvió las citas inventadas, pero obligó a decidir contra qué texto se verifica (el original o el saneado, R-02) y cómo tolerar tildes y espacios sin aceptar paráfrasis.
2. **Privacidad sin destruir el texto legal.** Las expresiones regulares que atrapan nombres y cédulas también atrapan frases de la ley o identificadores internos (R-01, R-04, R-05). Cada ajuste necesitó una prueba en ambos sentidos.
3. **Conciliar NFR-03 con NFR-06.** Un timeout de 2 s degradaría consultas legítimas que pueden tardar hasta 8 s. La solución (cortacircuitos más timeout configurable) cumple los dos requisitos solo bajo una interpretación que queda para decisión humana.

### 6.4 Lecciones aprendidas

- **No hay que confiar en la salida del modelo; hay que verificarla.** Las garantías de RF-02 y RF-09 no dependen de que el LLM obedezca: las impone el código (cita literal, cifra respaldada, estado confirmado). Gracias a eso, un modelo "obediente" a una inyección queda neutralizado.
- **Las skills deben poder fallar.** Las dos skills nuevas encontraron defectos reales en su primera ejecución, incluido uno en ellas mismas. Una skill que siempre da «OK» no aporta evidencia.
- **Hay que separar lo simulado de lo real.** Cada resultado de esta sección dice si viene de dobles de prueba o de un servicio real, y lo no medido se declara como no medido.
- **Que la IA se corrija sola no reemplaza la revisión humana.** Once errores los detectó y corrigió la propia IA. Las doce decisiones de criterio (P-01 a P-12) siguen esperando la revisión de una persona.

**Pruebas que pasan no equivalen a requisitos cumplidos.** Con todas las pruebas en verde, la revisión del PR #1 encontró cinco defectos que ninguna prueba cubría: repetir la extracción borraba revisiones humanas, dos copropiedades podían compartir identidad de documento, una mayoría del 80 % podía llegar al motor, la demo omitía los 15 días del art. 39 y la degradación no se probaba con la configuración entregada (R-13 a R-17). Cada uno se reprodujo primero con una prueba que fallaba.
