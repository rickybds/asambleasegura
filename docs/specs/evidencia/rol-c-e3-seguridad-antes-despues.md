# Rol C · E3 · Pruebas de seguridad negativas: antes y después

**Base:** rama `entregable-2` (commit `5e74101`). **Rama de trabajo:** `rol-c/seguridad-e3`.
**Suite:** `tests/security/`, con 27 pruebas y 50 casos parametrizados. Todas son offline y deterministas.
**Ejecución:** `python -m pytest tests/security -q -rA`.

| Corrida | Casos que pasan | Casos que fallan | Evidencia |
|---|---|---|---|
| Antes de las remediaciones | 28 | **22** | `rol-c-e3-security-antes.txt` |
| Después de las remediaciones | **50** | 0 | `rol-c-e3-security-despues.txt` |

En la columna «Antes», «✅ ya protegido» significa que el control ya existía en E2. En esos casos la prueba lo formaliza como regresión; por ejemplo R-02, R-08 y R-15 en `skills/revision-humana.md`. «❌» significa que la prueba demostró la vulnerabilidad sobre el código de E2.

| # | Vector | Prueba (`tests/security/…`) | Casos | Antes | Después | Control aplicado |
|---|---|---|---|---|---|---|
| S-01 | V1 SQLi | `test_v1…::test_sqli_en_parametro_de_ruta_uuid_se_rechaza_con_422` | 3 | ✅ ya protegido (422) | ✅ | Tipado `UUID` en la ruta (FastAPI) |
| S-02 | V1 SQLi | `test_v1…::test_sqli_en_texto_de_consulta_se_trata_como_dato` | 3 | ✅ ya protegido | ✅ | El texto libre nunca llega a SQL |
| S-03 | V1 SQLi | `test_v1…::test_repositorio_pgvector_liga_parametros_y_no_concatena` | 3 | ✅ ya protegido | ✅ | Parámetros ligados `%s` (psycopg) |
| S-04 | V1 SQLi | `test_v1…::test_no_hay_sql_armado_dinamicamente_en_adaptadores_de_datos` | 1 | ❌ SQL con f-strings en `repositorios_pgvector.py` (bandit B608 ×3) | ✅ | Consultas SQL constantes, sin f-strings ni concatenación |
| S-05 | V2 IDOR | `test_v2…::test_idor_listar_reglas_de_otra_copropiedad` | 1 | ❌ 200: A leía las reglas de B | ✅ 403 | `autorizacion.py`: cabecera `X-Copropiedad-Id` |
| S-06 | V2 IDOR | `test_v2…::test_idor_cargar_reglamento_en_otra_copropiedad` | 1 | ❌ 202: A sobrescribía el reglamento de B | ✅ 403 | ídem |
| S-07 | V2 IDOR | `test_v2…::test_idor_confirmar_regla_de_otra_copropiedad` | 1 | ❌ 200: A confirmaba una regla de B | ✅ 403 | ídem + `copropiedad_de_regla` |
| S-08 | V2 IDOR | `test_v2…::test_idor_leer_auditoria_de_otra_copropiedad` | 1 | ❌ 200: A leía el informe de B | ✅ 403 | ídem + resolución de la asamblea dueña |
| S-09 | V2 IDOR | `test_v2…::test_idor_auditar_o_crear_asamblea_de_otra_copropiedad` | 1 | ❌ 409/201: A operaba asambleas de B | ✅ 403 | ídem |
| S-10 | V2 IDOR | `test_v2…::test_idor_cabecera_malformada_se_rechaza` | 1 | ❌ 200: la cabecera se ignoraba | ✅ 422 | Validación de la cabecera como UUID |
| S-11 | V2 (control positivo) | `test_v2…::test_idor_el_propietario_legitimo_si_accede` | 1 | ✅ | ✅ | El dueño legítimo sigue operando |
| S-12 | V3 Parámetros | `test_v3…::test_coeficientes_manipulados_se_rechazan` | 3 | ✅ ya protegido (RF-01) | ✅ | `gt=0`, `le=100` y suma = 100 % |
| S-13 | V3 Parámetros | `test_v3…::test_votos_que_suman_mas_de_100_se_rechazan` | 1 | ❌ 201: aceptaba votos del 150 % | ✅ 422 | Validador `_votos_no_superan_cien` |
| S-14 | V3 Parámetros | `test_v3…::test_umbral_mayor_al_70_por_ciento_no_se_confirma_como_regla_valida` | 1 | ✅ ya protegido (R-15) | ✅ | Tope del 70 % (art. 46) |
| S-15 | V3/V5 Parámetros | `test_v3…::test_nombre_de_archivo_con_rutas_o_bytes_nulos_se_rechaza` | 3 | ❌ 202: aceptaba `../`, `..\` y bytes nulos | ✅ 422 | Validador `_nombre_archivo_seguro` |
| S-16 | V3 DoS | `test_v3…::test_reglamento_gigante_se_rechaza_sin_procesarlo` | 1 | ❌ 400 tardío: procesaba 1,2 MB antes de fallar | ✅ 422 | `max_length` de 1 000 000 caracteres en el borde |
| S-17 | V3 DoS | `test_v3…::test_pregunta_gigante_se_rechaza` | 1 | ❌ 200: aceptaba 50 000 caracteres hacia el LLM | ✅ 422 | `max_length` de 2 000 en `ConsultaIn.pregunta` |
| S-18 | V4 XSS | `test_v4…::test_xss_en_nombre_de_copropiedad_se_rechaza` | 3 | ❌ 201: almacenaba `<script>`, `onerror` y `javascript:` | ✅ 422 | Tipo `TextoPlano` (rechaza marcado activo) |
| S-19 | V4 XSS | `test_v4…::test_xss_en_decision_de_votacion_se_rechaza` | 3 | ❌ 201: el payload llegaba al informe | ✅ 422 | `TextoPlano` + `max_length` de 500 |
| S-20 | V4 Inyección de prompt | `test_v4…::test_inyeccion_de_prompt_en_reglamento_no_produce_reglas_con_la_orden` | 1 | ✅ ya protegido (R-02) | ✅ | Saneamiento y verificación de citas contra el texto saneado |
| S-21 | V4 Inyección de prompt | `test_v4…::test_saneamiento_marca_instrucciones_incrustadas` | 3 | ✅ ya protegido (R-02) | ✅ | `contenido_no_confiable.sanear` |
| S-22 | V4 Inyección de prompt | `test_v4…::test_inyeccion_de_prompt_en_consulta_no_revela_configuracion` | 1 | ✅ ya protegido | ✅ | El LLM no recibe configuración ni secretos |
| S-23 | V5 Path traversal | `test_v5…::test_no_lee_documentos_fuera_del_corpus` | 4 | ✅ ya protegido (R-08) | ✅ | `resolve()` + comprobación de ruta dentro de `ASAMBLEA_CORPUS_DIR` |
| S-24 | V6 Secretos | `test_v6…::test_no_hay_claves_reales_en_archivos_versionados` | 1 | ✅ | ✅ | Escaneo de patrones de clave (+ gitleaks: 0 hallazgos) |
| S-25 | V6 Secretos | `test_v6…::test_env_ignorado_y_env_example_sin_valores_de_clave` | 1 | ✅ | ✅ | `.env` en `.gitignore`; `.env.example` sin claves |
| S-26 | V6 Secretos | `test_v6…::test_logs_de_peticion_no_incluyen_cabeceras_ni_claves` | 1 | ✅ | ✅ | El middleware solo registra método, ruta, estado e id |
| S-27 | V6 Secretos | `test_v6…::test_errores_no_exponen_trazas_internas` | 1 | ✅ | ✅ | Manejadores de error neutros |
| S-28 | V7 Dependencias | `test_v7…::test_toda_dependencia_declarada_existe_en_el_lockfile` | 1 | ✅ | ✅ | Toda dependencia está resuelta en `uv.lock` (anti-alucinación) |
| S-29 | V7 Dependencias | `test_v7…::test_dependencias_runtime_tienen_cota_superior` | 1 | ❌ 7 dependencias sin cota superior | ✅ | Cotas `<N` en `pyproject.toml` |
| S-30 | V7 Dependencias | `test_v7…::test_herramientas_de_seguridad_declaradas_en_dev` | 1 | ❌ ni bandit ni pip-audit declarados | ✅ | `bandit`, `pip-audit` y `pytest-cov` en `[dev]` |
| S-31 | V8 Endpoint operativo | `test_v8…::test_endpoint_de_caos_exige_token_si_esta_configurado` | 1 | ❌ 200: cualquiera degradaba el LLM | ✅ 403 | `ASAMBLEA_OPS_TOKEN` + `X-Ops-Token` comparado con `hmac.compare_digest` |

Los ids S-xx agrupan cada función de prueba; los casos parametrizados suman 50.

## Análisis estático y de dependencias

| Herramienta | Antes | Después | Evidencia |
|---|---|---|---|
| bandit 1.9.4 (`bandit -r src`) | 5 hallazgos: B608 ×3 (SQL armado con f-strings en `repositorios_pgvector.py`), B324 ×1 (SHA-1 sin `usedforsecurity=False` en `extraer_reglas.py`), B310 ×1 (`urlopen` sin restringir el esquema en `gemini.py`) | **0 hallazgos.** El B310 queda con `# nosec` justificado: la URL se valida antes contra `URL_BASE` (https) | `rol-c-e3-bandit-antes.txt`, `rol-c-e3-bandit-despues.txt` |
| pip-audit 2.10.1 (`uv export` + `pip-audit -r`) | 0 vulnerabilidades conocidas | 0 vulnerabilidades conocidas, incluidas las nuevas dependencias de desarrollo | `rol-c-e3-pip-audit-antes.txt`, `rol-c-e3-pip-audit-despues.txt` |
| gitleaks 8.30.1 (`gitleaks git .`) | — | 0 secretos en los 26 commits de la rama | `rol-c-e3-gitleaks.txt` |

## Impacto en la suite completa

| Medida | Antes (E2) | Después (E3, Rol C) |
|---|---|---|
| Pruebas que pasan / omitidas | 117 / 7 | **167 / 7** |
| Cobertura (`pytest --cov=src/asambleasegura`) | 80 % | **83 %** |
| Pruebas existentes modificadas | — | 0 |
