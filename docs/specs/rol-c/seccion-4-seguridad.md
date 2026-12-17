# 4. Modelado de amenazas y seguridad del código generado

*Responsable: Ricardo Santamaría (Rol C). Borrador para `grupo-5-e3.pdf`. Detalle completo en `docs/specs/sdd/05-modelado-amenazas.md` y `docs/specs/evidencia/rol-c-e3-*`.*

## 4.1 Método

Aplicamos STRIDE a las tres fronteras de confianza de AsambleaSegura:

1. Cliente → API FastAPI.
2. Aplicación → datos (PostgreSQL + pgvector y el directorio `corpus/`).
3. Aplicación → proveedor LLM.

Cada amenaza se clasificó según OWASP Top 10 (2021) y, para la parte generativa, según OWASP Top 10 para LLM. Las pruebas negativas se escribieron **antes** de tocar el código y se ejecutaron sobre la rama `entregable-2` para demostrar cada vulnerabilidad. Después se aplicaron los controles y se repitió la ejecución. Todo el código y las pruebas los generó un asistente de IA (Claude Code) bajo revisión del responsable.

## 4.2 Vectores analizados

| Vector | STRIDE / OWASP | Cómo aplica a AsambleaSegura | Severidad | Control |
|---|---|---|---|---|
| V1 Inyección SQL | T · A03 | SQL armado con f-strings en el repositorio pgvector (generado por IA en E2) | Media | Consultas constantes con parámetros ligados y rutas tipadas como UUID |
| V2 IDOR entre copropiedades | I, E · A01 | Con el UUID de otra copropiedad se leían sus reglas e informes, se cambiaba su reglamento y se confirmaban sus reglas | **Alta** | Cabecera `X-Copropiedad-Id`, comparación con la dueña del recurso y 403 |
| V3 Parámetros y DoS | T, D · A04 | Votos que suman más del 100 %, textos de varios MB hacia los embeddings y el LLM, `nombre_archivo` con `../` | Media | Validación en el borde (Pydantic) |
| V4 XSS e inyección de prompt | T, S · A03, LLM01 | `<script>` almacenado en nombres y decisiones; instrucciones incrustadas en el reglamento | Alta / Media | Tipo `TextoPlano`; saneamiento y verificación de citas contra el texto saneado |
| V5 Path traversal | I · A01 | Lectura de archivos fuera del corpus (R-08, E2) | Alta | Ruta resuelta y confinada a `ASAMBLEA_CORPUS_DIR` |
| V6 Secretos | I · A02, A05 | Claves del LLM o de la base de datos en el repositorio, los logs o los errores | Alta | `.env` ignorado, cabecera `x-goog-api-key`, logs mínimos; gitleaks sin hallazgos |
| V7 Dependencias alucinadas o vulnerables | T · A06 | Paquetes propuestos por la IA; 7 dependencias sin cota superior | Media | Todo resuelto en `uv.lock`, cotas `<N`, pip-audit |
| V8 Endpoint operativo abierto | D, E · A01 | `POST /ops/llm/caos` permitía a cualquiera degradar el LLM | Media | Token opcional `ASAMBLEA_OPS_TOKEN` con comparación en tiempo constante |

## 4.3 Hallazgos de seguridad en el código generado por la IA

1. **El IDOR (V2) es el hallazgo más grave.** La IA generó en E2 routers correctos frente al contrato OpenAPI, pero sin ninguna noción de a quién pertenece cada recurso. Las 117 pruebas de E2 pasaban porque nunca usaron dos copropiedades a la vez. Es una *prueba engañosa por omisión*: la cobertura era alta, pero el escenario adversarial no existía.
2. **SQL dinámico «seguro por casualidad» (V1).** Los valores interpolados eran constantes, así que no había inyección explotable. Aun así, la IA eligió el patrón f-string, que bandit marca (B608 ×3) y que basta un cambio para volver explotable.
3. **Endpoints y validaciones pensados solo para el camino feliz (V3, V8).** Los votos podían sumar el 150 %, los textos no tenían tope de tamaño y el endpoint de caos quedó abierto.
4. **Hallazgos de bandit de menor impacto:** SHA-1 usado como identificador sin `usedforsecurity=False` (B324) y `urlopen` sin restringir el esquema (B310).
5. **Lo que la IA hizo bien:** pip-audit no encontró vulnerabilidades, gitleaks no encontró secretos y no hubo paquetes inventados (toda dependencia está resuelta en `uv.lock`).

## 4.4 Resultados de las pruebas negativas (antes vs. después)

27 pruebas con 50 casos en `tests/security/`. Son offline y reproducibles con `pytest tests/security`.

| Vector | Casos | Fallaban antes | Pasan después |
|---|---|---|---|
| V1 Inyección SQL | 10 | 1 | 10 |
| V2 IDOR | 7 | 6 | 7 |
| V3 Parámetros / DoS | 10 | 6 | 10 |
| V4 XSS / inyección de prompt | 11 | 6 | 11 |
| V5 Path traversal | 4 | 0 (ya corregido en E2, R-08) | 4 |
| V6 Secretos | 4 | 0 | 4 |
| V7 Dependencias | 3 | 2 | 3 |
| V8 Endpoint operativo | 1 | 1 | 1 |
| **Total** | **50** | **22** | **50** |

| Herramienta | Antes | Después |
|---|---|---|
| bandit (SAST) | 5 hallazgos (1 alto, 4 medios) | 0 |
| pip-audit (SCA) | 0 vulnerabilidades | 0 vulnerabilidades |
| gitleaks (secretos) | — | 0 en 26 commits |
| Suite completa | 117 pasan · cobertura 80 % | 167 pasan · cobertura 83 % |

Ninguna prueba existente se modificó para que pasara. Los 28 casos que ya pasaban «antes» formalizan controles de E2 (R-02, R-08, R-15) como pruebas de regresión de seguridad.

## 4.5 Riesgo residual

El control de V2 se basa en una cabecera declarada por el cliente y no en una credencial. Si la cabecera no llega, se conserva el comportamiento anterior por compatibilidad. Para pasar a producción hace falta autenticación con un token firmado que traiga la copropiedad. Además, la detección de inyección de prompt es heurística, y `TextoPlano` no reemplaza el escape de salida en la interfaz.
