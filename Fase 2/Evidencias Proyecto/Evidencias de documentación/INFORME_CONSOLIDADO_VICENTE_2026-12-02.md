# Informe consolidado — frente Vicente — 2 de diciembre de 2026

Preparado por Claude (vía Vicente) para definir la estrategia única de integración. **Solo análisis:** no se modificó código, no hubo commits, merges ni despliegues. Validación humana: pendiente.

> **Sobre el formato.** El mensaje original de Sebastián con sus 10 secciones no estaba disponible; Vicente transmitió los temas 1–6. Esta división en 10 es una propuesta: ajustar títulos y orden al original antes de compartir.

**Referencias.** Backend y UI: `wellq-base/` = `Fase 2/Evidencias Proyecto/Evidencias de sistema/Aplicación/wellq-base/`. Las rutas `mvp/…` y `tests/…` son relativas a esa carpeta. Commit auditado: `886bc33`.

**Cómo se verificó.** Git y GitHub (lectura), suite ejecutada sobre exportaciones de los commits, pruebas descartables contra una base local temporal (eliminada) y la demo pública en navegador. Entrar a los perfiles registra eventos `select_demo_profile` en la auditoría de la demo; no se creó ningún paciente, vínculo ni archivo.

## 1. Resumen ejecutivo

- El flujo admin → operador → profesional → paciente existe, pasa **112 pruebas y 15 subcasos** y se recorrió en la URL pública el 1-12 (`BITACORA_PROGRESO.md`).
- La rama está al día con su remoto y **25 commits por delante de `main`, 0 por detrás**: integra sin conflictos.
- El **PR #11** (Sebastián/Codex) agrega un commit sobre esta rama, mejora la carga y no genera conflictos. Recomendación: revisarlo y aceptarlo. **Aún no está en la demo.**
- **Cuatro problemas a cerrar antes del 9:** exámenes cargados antes de asignar profesional que nunca le aparecen (H1), CI de integración en rojo (H2), error 503 con ids que difieren solo en mayúsculas (H3) y dependencias con avisos de seguridad (H4).
- **No está listo para datos reales.** Es una demo sintética con entrada abierta y sin auditoría inmutable.

**Corrección de un reporte anterior:** el aviso que "quedaba visible tras Cambiar perfil" era un **falso positivo**. Se leyó el texto de un elemento oculto. En la demo, tras salir, `#notice` queda `hidden` y no se ve; `clearNotice()` se llama en `mvp/static/app.js:144`. No hay nada que arreglar.

## 2. Estado actual del desarrollo

| Dato | Valor verificado |
|---|---|
| Rama | `feature/patients-care-team-contract-2026-11-30`, desde `origin/main` (`c85c191`) |
| Último commit local y remoto | `886bc33` en ambos; nada sin pushear; árbol limpio antes de este informe |
| Cambio total sobre `main` | 14 archivos, +1815 / −35 |
| Dependencias nuevas | Ninguna: `requirements.txt` y `requirements.lock.txt` idénticos a `main` |
| Código en la demo | `8d34bb6`; los commits posteriores son solo documentación |

| Funcionalidad | Estado | Evidencia |
|---|---|---|
| Roles `operator` y `admin` | Implementado | `c6d2d6e`, `mvp/security.py:11` |
| Alta, búsqueda y lectura de pacientes | Implementado; falla H3 | `8af8abd`, `c7c40c9`, `16bfe12`; `mvp/app.py:357-416` |
| Asignación y listado de vínculos (ST-027) | Implementado; sin baja de vínculo; ratificación pendiente | `7cf2d70`, `d2469cd`; `mvp/app.py:423`, `:490` |
| Exámenes internos/externos por staff | Parcial por H1 | `d510d2e`; `mvp/app.py:507` |
| Video MP4 | Implementado, validación estructural mínima | `2be6603`; `mvp/documents.py` |
| Radiografía `xray_image` | Implementado para staff; el paciente no puede marcarla | `d2ff9c0` |
| Aislamiento "misma clínica" | Parcial: garantiza `client_id`; con varias clínicas por tenant no separa pacientes | `b2a615d` |
| UI de los 4 perfiles | Implementado como stopgap | `34d96f0`…`6272704`; `mvp/static/staff.js` |
| Código de acceso de paciente | Implementado como mecanismo de demo; reutilizable 24 h | `b41e270`; `mvp/app.py:167`, `:447` |
| Arranque concurrente serverless | Corregido | `8d34bb6`, `tests/test_mvp.py:461` |

**Pendiente:** baja de vínculos, edición de pacientes, ratificación del contrato, autenticación real, diseño final.

**Pruebas.** `test_patients_contract.py`, `test_mvp.py`, `test_domain.py` y `test_ranges.py`: 112 aprobadas en `886bc33` y también en `f69e636` (PR #11), contra MongoDB local. La suite **no** cubre H1 ni H3, y no hay pruebas automáticas de navegador para la UI de staff.

**Nota de fechas.** Dos entradas de bitácora dicen "7 de diciembre", pero sus commits son del 30-11.

## 3. Integración del proyecto

### PR #11 — `fix/preparacion-demo-wellq-2026-12-02`
Abierto, apunta a **esta rama, no a `main`**. Un commit (`f69e636`), +92/−15 en `staff.js`, `style.css` y bitácora. Sin revisiones. GitHub: `MERGEABLE`, `UNSTABLE` por el check de integración.

- **Aporta:** limpia el borrador al cambiar de paciente, bloquea controles durante el envío, renueva la clave de idempotencia si cambia centro o tipo, filtra el selector en radiografía y mejora la grilla.
- **No aborda** H1, H3 ni H4: no toca backend.
- **Verificado aquí:** diff leído, suite completa en verde y fusión simulada sin conflictos. Su interfaz no se probó en navegador en esta revisión.

### Comparación de ramas

| Rama | Contenido | Fusión simulada con esta rama |
|---|---|---|
| `main` | Base FastAPI | Sin conflictos; `main` es ancestro |
| PR #11 | Ajustes de UI | Sin conflictos |
| `fix/sec-04-dependencias-vulnerables-2026-10-30` | Parches de 4 dependencias | Sin conflictos |
| `docs/pauta-evaluacion-3-y-esqueleto-2026-11-11` | Documentación | Sin conflictos |
| `develop` (Aron) | React/Express en `Wellq/` | Sin conflictos de texto, pero suma **718 archivos y 298.124 líneas** respecto de la base común con `main` |
| `feature/ux-responsive-seguridad-2026-11-18` | Seguridad y UX sobre `develop` | Conflicto en `BITACORA_PROGRESO.md` |
| `docs/deploy-vercel-2026-11-19` | Documentación | Conflicto en `BITACORA_PROGRESO.md` |

Sin conflicto de texto no significa compatible: son dos aplicaciones distintas.

### Duplicaciones
- **Backends:** FastAPI (`wellq-base`), Express (`Wellq/Back-end/src`) y una copia del FastAPI en `Wellq/Back-end/python-fastapi` (245 archivos, `develop`).
- **Frontends:** JS plano (`mvp/static`) y React (`Wellq/Front-end/src`). Se repiten listado, carga, validación, visor PDF, i18n y tema.
- **Artefactos versionados:** `Wellq/Front-end/dist` (212 archivos) y PDF.js repetido.
- **Despliegues:** `wellq-mvp` (Sebastián), `wellq-mvp-preview` y `wellq-app`/`wellq-api` (Vicente).

### Estrategia recomendada
1. Base única: `wellq-base` FastAPI, como se acordó el 30-11 según la bitácora.
2. Revisar e integrar PR #11 en esta rama.
3. Corregir bloqueantes en ramas cortas.
4. PR único a `main`, con aprobación de otro integrante.
5. **No fusionar `develop` antes del 9.** Conservarla intacta como referencia visual y llevar ideas de Aron a `mvp/static` como CSS y marcado.
6. Conservar la rama de seguridad de `Wellq/` como evidencia.
7. Elegir una sola URL de demo.

**De esta rama debe incorporarse todo lo funcional:** contrato, endpoints, roles, pruebas, corrección de arranque y UI de staff (esta última reemplazable visualmente).

## 4. Cumplimiento de Alloxentric

| Requisito | Estado | Evidencia y brecha |
|---|---|---|
| API-First | Parcial | `docs/CONTRATO_API_PACIENTES_EXAMENES.md` (`769f754`, `522f63c`), rutas `/api/v1`. Conviven rutas sin versión (`/api/patients`); sin ratificar; Swagger/ReDoc deshabilitados (`mvp/app.py:70`) |
| Multi-tenancy `client_id` | Implementado en las rutas auditadas | Sale del usuario en BD identificado por el JWT (`mvp/app.py:91-120`); índices compuestos (`mvp/database.py`); `test_cross_tenant_exam_creation_is_404`. Brecha: no separa clínicas de un mismo tenant |
| RBAC | Implementado | `mvp/security.py:11` y `staff_access`, `mvp/app.py:332` (`c6d2d6e`); `test_permissions_match_contract` |
| JWT | Implementado con límites | HS256, `iss`, `aud`, `exp` 45 min, `jti` (`mvp/security.py:43-52`); `test_expired_and_tampered_tokens`. Sin revocación por token ni refresh; se revoca desactivando al usuario |
| Feature gating backend | Parcial | `access`/`staff_access`; `test_feature_gate_and_live_user_revocation`. Pacientes y vínculos usan el feature genérico `clinical_tests`; el login por código no lo consulta (sus datos sí quedan bloqueados) |
| Auditoría de cinco dimensiones | Parcial | `staff_event`, `mvp/app.py:341`. Sin evento en descarga de archivo, búsqueda, lectura ni denegación por permiso (comprobado: 0 eventos) |
| Auditoría **inmutable** | Pendiente | Misma base, registros modificables (comprobado con `update_many`); sin WORM ni encadenado |
| i18n ES/EN | Implementado en pantallas revisadas | `copy.es`/`copy.en`, `data-i18n`; `34d96f0`…`b41e270`; captura 06. Datos sembrados solo en inglés |
| Claro/oscuro | Implementado en pantallas revisadas | Variables CSS en `style.css` (`d6201ba` y siguientes); capturas 02 y 06. Contraste WCAG no medido |
| Seguridad de datos médicos | Parcial, **no apto para datos reales** | Nombres de BD restringidos (`mvp/settings.py`), CSP/`nosniff`/`no-store` (`mvp/app.py:73-81`), HSTS de Vercel. Sin cifrado a nivel de aplicación, retención ni autenticación real |
| Cifrado en reposo, red y respaldos de Atlas | No verificable | Sin acceso a la configuración del cluster |

## 5. Auditoría visual y UX

Capturas propias del 2-12 en `https://wellq-mvp-preview.vercel.app`, carpeta `capturas-informe-2026-12-02/`. La demo **no incluye PR #11** (verificado: `staff.js` público no contiene `clearStaffUploadDraft`). La base está limpia, así que los listados aparecen casi vacíos.

| Pantalla | Estado | Observación |
|---|---|---|
| [Entrada](capturas-informe-2026-12-02/01-entrada.jpg) | Mejorable | Clara, pero el titular habla solo del paciente y hay cuatro botones más el código, que quedan bajo el pliegue |
| [Admin](capturas-informe-2026-12-02/02-admin.jpg) | Pendiente de diseño | Tres columnas densas; "Buscar" pegado al campo; botones que saltan de línea; "Asignar" activo aunque no haya opción |
| [Operador](capturas-informe-2026-12-02/03-operador.jpg) | Pendiente de diseño | Muestra `clinician_alpha` en vez del nombre; formulario activo sin paciente elegido; solo ve cargas de su sesión |
| [Profesional](capturas-informe-2026-12-02/04-profesional.jpg) | Mejorable | La carga ocupa lo principal y la revisión queda bajo el pliegue; tarjetas pegadas |
| [Paciente](capturas-informe-2026-12-02/05-paciente.jpg) | Aceptable | Simple; texto de ayuda repetido; estado vacío sin guía |
| [Admin en inglés y claro](capturas-informe-2026-12-02/06-admin-en-claro.jpg) | Funcional | Traducción y tema correctos en lo visible |
| [Admin móvil 375 px](capturas-informe-2026-12-02/07-admin-movil-375.jpg) | Mejorable | Sin desborde horizontal (375/375), pero desplazamiento largo y cabecera alta |

Transversal: selector de archivo nativo; aviso "Interfaz mínima provisoria" visible. PR #11 mejora "Asignar" sin opción, formulario sin paciente y espaciados, según su código.

**No probado:** teléfono físico, Safari, lector de pantalla, contraste.

## 6. Seguridad y calidad

| ID | Hallazgo real | Criticidad | Antes del 9 |
|---|---|---|---|
| H1 | **Examen cargado antes de asignar profesional nunca le aparece.** `clinician_ids` se fija al subir (`mvp/app.py:566`) y se exige al leer (`:224`). Reproducido: carga 201, vínculo 201, el profesional ve 0; una segunda carga sí aparece. Igual para un profesional agregado después | Alta | **Bloqueante** |
| H2 | **CI de integración en rojo** en la rama base y en PR #11: `mongo:8.0.26` no arranca con el kernel ≥ 6.19 del runner (`.github/workflows/mvp.yml`). No es fallo del código, pero deja sin verificación automática los PR | Alta (proceso) | **Bloqueante** |
| H3 | Ids que difieren solo en mayúsculas (`Caso_A`, `caso_a`): ambos se crean, el segundo código de acceso devuelve **503 `DATABASE_UNAVAILABLE`** por colisión del correo en minúsculas (`mvp/app.py:469`). Reproducido | Media | **Bloqueante** (corrección corta) |
| H4 | `pip-audit` informa avisos en `pillow` 12.3.0 (42), `pypdf` 6.19.0 (18), `certifi`, `dnspython`, `opentelemetry-api` y `pymongo`. `pillow` y `pypdf` procesan archivos subidos. No se evaluó explotabilidad uno a uno. La rama `sec-04` sube `certifi`, `opentelemetry-api`, `pymongo` y `pypdf`; **no** `pillow` (corregido en 13.0.0) ni `dnspython` | Alta | **Bloqueante** |
| H5 | Demo pública: cualquiera obtiene token de admin u operador (`mvp/app.py:183`), sin límite de intentos (40 seguidos: 200). Puede llenar la base o subir documentos reales pese al aviso | Alta si se difunde | **Decisión obligatoria**: restringir o aceptar por escrito |
| H6 | Descargas, búsquedas, lecturas y denegaciones sin auditoría | Alta para producto, media para demo | Auditar al menos descargas, o declararlo |
| H7 | Auditoría modificable | Alta para producto | Declararlo; no es alcanzable bien antes del 9 |
| H8 | Código de acceso reutilizable hasta vencer (dos ingresos: 200, 200) | Media | No; declararlo |
| H9 | Límite de intentos en memoria por instancia y por IP vista (`mvp/app.py:145`); no es global en serverless. Detrás de Vercel no se verificó qué IP recibe | Media | No; declararlo |
| H10 | Sobre 4,5 MB Vercel responde 413 en texto plano y `api()` espera JSON; la UI corta antes, en 4 MiB | Baja | No |

**Resuelto:** colisión de colecciones en el primer arranque (`8d34bb6`). **Descartado:** aviso de "Cambiar perfil". **Secretos:** una búsqueda por patrón de URIs de MongoDB con credenciales y claves `nvapi-` no encontró coincidencias en esta rama, PR #11 ni `develop`; los únicos `.env` hallados son `.env.example`. No se analizó el historial completo.

## 7. Calidad de pruebas y CI

| Elemento | Estado |
|---|---|
| Suite local | 112 + 15 subcasos, en `886bc33` y `f69e636` |
| Check "Synthetic domain checks" | Aprobado en PR #11 |
| Check "MongoDB MVP checks" | Falla al iniciar el contenedor (H2); las pruebas no llegan a correr |
| Flujo en URL pública | Recorrido el 1-12 con `8d34bb6`; no repetido hoy para no escribir datos |
| Regresión de H1 y H3 | Falta |
| UI de staff | Sin pruebas automáticas |

## 8. Riesgos para la demo

| Riesgo | Mitigación |
|---|---|
| Cargar antes de asignar (H1) | Corregirlo; mientras tanto, asignar **siempre** primero |
| Dos URLs con versiones distintas | Elegir una y difundir solo esa |
| Arranque en frío: 3,9–4,8 s medidos el 1-12; hasta 10,4 s en la de octubre | Abrir la URL minutos antes |
| Terceros alterando la demo | Cerrar H5, limpiar antes y tener respaldo local ensayado |
| Cambios de último minuto | Congelar código el 8 |
| Integrar `develop` a última hora | No hacerlo antes del 9 |

## 9. Plan hasta el 9 de diciembre

Propuesta; las asignaciones las confirma el equipo.

| Fecha | Vicente | Sebastián | Aron |
|---|---|---|---|
| 2–3 dic | Revisar PR #11; confirmar decisiones de la sección 10 | Corregir CI (H2); consolidar informes | Auditar pantallas y entregar prioridades visuales |
| 4–5 dic | H1 y H3 con pruebas de regresión | Dependencias (H4) desde `sec-04` más `pillow` y `dnspython`; suite completa | Mejoras visuales de admin y operador sobre `mvp/static`, sin cambiar el contrato |
| 6 dic | H5/H6 según lo decidido | Revisar los PR de Vicente; PR único a `main` | Profesional, paciente y móvil |
| 7 dic | Desplegar preview autorizado y recorrer el flujo | Verificar seguridad y aislamiento en la URL | Probar teléfono real, Safari, ES/EN y temas |
| 8 dic | Congelar, limpiar base, ensayo 1 | Guion y respaldo local | Capturas finales, ensayo 1 |
| 9 dic | Demo | Demo | Demo |

Criterios de cambio: cada PR lo revisa alguien distinto de su autor; `staff.js` lo toca una persona a la vez (Aron entra después de integrar PR #11). Si falta tiempo: H1 → H2 → H4 → H3 → H5 → visual.

## 10. Decisiones requeridas y respaldo

**Decisiones del equipo**
1. ¿Se confirma `wellq-base` como base y `develop` como referencia visual?
2. ¿Se acepta PR #11 tras revisión?
3. ¿Qué URL se muestra el 9 y el 12?
4. H5: ¿restringir la entrada o aceptar el riesgo?
5. H1: ¿un profesional nuevo debe ver los exámenes anteriores? Es una regla clínica de acceso; conviene confirmarla con Karina/Alloxentric.
6. ¿Quién ratifica el contrato y los botones de admin/operador?
7. ¿Se sustituye el código de demo por autenticación real después del 12?

**No implementar sin aprobación:** IA clínica (ST-004 sigue abierto).

**Respaldo**
- Ramas: `feature/patients-care-team-contract-2026-11-30` (`886bc33`), `fix/preparacion-demo-wellq-2026-12-02` (`f69e636`), `main` (`c85c191`), `develop` (`b7dd9c3`).
- PR y CI: https://github.com/seebago/capstone/pull/11 · https://github.com/seebago/capstone/actions/runs/46872909263/job/143431481348
- Documentos: `BITACORA_PROGRESO.md`, `BITACORA_STAKEHOLDERS.md`, `wellq-base/DEPLOYMENT.md`, `wellq-base/docs/CONTRATO_API_PACIENTES_EXAMENES.md`.
- Las pruebas descartables de H1, H3, H5, H6, H7 y H8 no quedaron en el repositorio; deben volver como pruebas de regresión.
