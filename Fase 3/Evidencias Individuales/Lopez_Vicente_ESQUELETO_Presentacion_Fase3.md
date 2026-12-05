# Esqueleto de presentación individual — Vicente López, Fase 3 (defensa 12-dic-2026)

> **Versión actualizada el 5-12-2026.** El borrador original es del 11-11 (rama `docs/pauta-evaluacion-3-y-esqueleto-2026-11-11`, commit `f255b2e`, nunca fusionada). Esta versión incorpora el trabajo de noviembre y diciembre y corrige referencias obsoletas. Los hashes se verificaron con `git log` el 5-12.

**Importante — corrige un supuesto equivocado:** el `GUION_EXPOSICION_20_MIN_FASE2_2026-10-24.md`
que ya existe en el repositorio fue escrito como una exposición **grupal**
(con minutos asignados a Vicente, Sebastián y Aron por separado). El
Programa de Asignatura PTY4614 dice explícitamente que la Evaluación 3 es
una **"Presentación individual Proyecto APT a comisión"**, con **nota
particular para cada integrante**. No se puede reutilizar ese guion tal
cual — cada integrante necesita su propio esqueleto de 20 minutos,
contando el proyecto completo desde su propio rol, no un fragmento.

**Duración:** máximo 20 minutos, incluyendo preguntas de la comisión
(docente(s) + Dirección de Carrera). Mapeado contra RA3 (IL 3.1, 3.2, 3.3)
— ver `RESUMEN_PAUTA_EVALUACION_3.md` en esta misma carpeta.

## Estructura propuesta (ajustar tiempos al ensayar)

| Minuto | Sección | Contenido | Mapea a |
|---|---|---|---|
| 0:00–1:00 | Portada y rol | Quién soy, mi rol (líder de equipo), WellQ Medical Exams y el encargo real de Alloxentric | IL 3.2 |
| 1:00–2:30 | Relevancia | Trazabilidad paciente–profesional de exámenes, multi-tenant y datos de salud sensibles (Chile/UK); por qué importa para el perfil de egreso | IL 3.1 |
| 2:30–3:30 | Objetivos | Objetivo general y específicos | IL 3.1 |
| 3:30–5:00 | Metodología | Proceso real documentado en lugar de Scrum simulado; Git y bitácoras como fuente única de verdad; trabajo con asistentes de IA bajo reglas explícitas (`AGENTS.md`: verificar antes de afirmar, ninguna IA valida su propio trabajo) | IL 3.1 |
| 5:00–10:00 | Desarrollo (mi aporte específico) | Ver detalle abajo: coordinación y seguridad (Fase 2) y contrato de pacientes, roles, radiografías, interfaz mínima y despliegue (noviembre–diciembre) | IL 3.1, IL 3.3 |
| 10:00–12:00 | Demo en vivo | Admin registra y asigna paciente → operador sube radiografía externa → profesional la revisa y sube examen interno → admin emite código → paciente entra y ve sus exámenes. **Asignar siempre antes de cargar** (ver pendientes) | IL 3.1, IL 3.3 |
| 12:00–13:30 | Evidencias | Bitácoras, PR #12, suite de 112 pruebas, informe consolidado del 2-12 con capturas | IL 3.1 |
| 13:30–15:30 | Intereses y proyecciones | Basado en mi diario 3.1 (ver nota al final): seguridad y cumplimiento como parte de cómo lidero, no como revisión final; fortalezas ejercitadas y debilidad de coordinación que persistió | IL 1.2 / RA2 |
| 15:30–16:30 | Cierre | Qué se construyó, qué queda pendiente (honesto) y próximos pasos | IL 3.1 |
| 16:30–20:00 | Preguntas | Reservado; ver respuestas preparadas abajo | IL 3.3 |

## Desarrollo: mi aporte específico (detalle)

**Fase 2 (septiembre–octubre)**
- Liderazgo del equipo, organización del repositorio y bitácoras (`BITACORA_PROGRESO.md`, `BITACORA_ARQUITECTURA.md`, `BITACORA_STAKEHOLDERS.md`).
- Verificación en vivo del MVP y registro de bugs encontrados.
- Triaje del informe de seguridad externo de Alloxentric (39 hallazgos, SEC-01 crítico) y plan de remediación (rama `docs/plan-remediacion-seguridad-2026-10-30`, sin fusionar).

**Noviembre–diciembre (rama `feature/patients-care-team-contract-2026-11-30`, desde `main`)**

| Qué | Por qué importa | Evidencia |
|---|---|---|
| Contrato de API de pacientes, asignación y exámenes | API-First: el contrato se publicó antes de implementar | `769f754`, `522f63c`; `wellq-base/docs/CONTRATO_API_PACIENTES_EXAMENES.md` |
| Roles `admin` y `operator` con permisos explícitos | RBAC validado en backend | `c6d2d6e` |
| Alta, búsqueda y lectura de pacientes; asignación paciente–profesional | Cierra ST-027: antes los vínculos solo existían sembrados a mano | `8af8abd`, `c7c40c9`, `16bfe12`, `7cf2d70`, `d2469cd` |
| Exámenes con origen interno/externo y centro; MP4 | Responde al alcance acordado con Sebastián | `d510d2e`, `2be6603` |
| Radiografías como tipo explícito (`xray_image`) | Sin interpretación automática: no hay IA clínica aprobada (ST-004) | `d2ff9c0` |
| Aislamiento "misma clínica" y entre tenants con pruebas dedicadas | `client_id` siempre desde el usuario del JWT, nunca del cliente | `b2a615d` |
| Interfaz mínima de los 4 perfiles y código de acceso para pacientes nuevos | Permite mostrar el flujo completo sin curl ni Postman | `34d96f0`…`6272704`, `b41e270` |
| Despliegue en Vercel + Atlas y corrección de arranques concurrentes | Bug real que no aparecía en local: 500 en el primer arranque | `8d34bb6`; https://wellq-mvp-preview.vercel.app |
| Informe consolidado para la integración del equipo | Estado, cumplimiento, seguridad y plan con evidencia | `76d9882` |

Resultado verificable: **112 pruebas y 15 subcasos** aprobados contra MongoDB real (último commit de código `8d34bb6`).

## Respuestas preparadas

- **"¿Dónde está la IA clínica?"** No está implementada: el alcance de la IA sigue abierto (ST-004) y no se implementa diagnóstico ni interpretación sin aprobación. El visor de radiografías lo dice explícitamente.
- **"¿Qué está en Git y qué es de palabra?"** Todo lo anterior tiene commit y está pusheado. Pero la rama de pacientes **no está fusionada** a `main` ni a `develop` (PR #12, abierto el 5-12, pendiente de revisión de Sebastián).
- **"¿Cuál es tu aporte verificable, no solo de coordinación?"** Backend, pruebas, interfaz mínima, despliegue y la corrección de un bug de producción, con hashes concretos.
- **"¿Por qué hay dos aplicaciones (FastAPI y React/Node)?"** `develop` contiene el prototipo React/Node de Aron; el equipo acordó el 30-11 usar el MVP FastAPI de `main` como base y el prototipo como referencia visual. La consolidación sigue pendiente.
- **"¿Está listo para datos reales?"** No. Es una demo sintética: entrada sin autenticación real y auditoría no inmutable.

## Pendientes reales al 5-12 (decirlos con honestidad)

- **Integración:** la rama de pacientes no está fusionada. PR #12 hacia `develop` abierto, sin conflictos de texto, pero lleva también 37 commits de `main` que `develop` nunca recibió. PR #11 de Sebastián sobre la misma rama sigue abierto.
- **Errores conocidos sin corregir:** un examen subido antes de asignar al profesional no le aparece; 503 al emitir código de acceso con ids que solo difieren en mayúsculas; dependencias con avisos de seguridad (`pillow`, `pypdf`).
- **CI:** el check de integración falla al iniciar el contenedor de MongoDB en GitHub (no por el código).
- **Demo pública:** cualquiera con el enlace entra como admin.
- **SEC-01:** el plan de remediación (rama `docs/plan-remediacion-seguridad-2026-10-30`) no está fusionado y no hay registro en `main` de su cierre.
- **Interfaz:** provisoria; el diseño final de Aron está en `develop` y no está integrado.

## Pendiente antes de dar esto por listo

- [ ] Ensayar y ajustar tiempos reales (esto es un borrador, no un ensayo registrado).
- [ ] Decidir el apoyo audiovisual (el programa lo permite, no lo exige).
- [ ] Confirmar con Sebastián y Aron que cada presentación es individual, no una porción de un guion compartido.
- [ ] Conseguir la rúbrica de "Ev For 3 - Autoevaluación" si existe en AVA.
- [ ] Antes de la demo: abrir la URL minutos antes (arranque en frío), confirmar base limpia y tener capturas de respaldo (`Fase 2/Evidencias Proyecto/Evidencias de documentación/capturas-informe-2026-12-02/`).
- [ ] Actualizar el Informe Final con los commits reales: en `main`, PR #5 fusionado en `1934056`; HEAD de `main` hoy es `db15725` (ya no `9ea1ab5`).

## Nota sobre los borradores citados

- **Diario 3.1:** existe solo en el computador de Vicente, `Claude outputs/Lopez_Vicente_3.1_APT122_DiarioReflexionFase3.docx` (10-11). Esa carpeta está en `.gitignore`; **no está en ninguna rama**.
- **Borrador del informe final 2.6:** existe solo localmente, `Claude outputs/borrador_2.6_informe_final.md` (22-10), también ignorado. Hay una versión relacionada, `Fase 2/Evidencias Grupales/BORRADOR_2.6_InformeFinal_WellQ.md`, en la rama local `docs/informe-final-borrador-2026-10-23` (`d0d1f46`), que **nunca se publicó en GitHub**.

## Registro de aporte de IA

| Fecha | IA | Aporte | Evidencia | Validación |
|---|---|---|---|---|
| 2026-12-05 | Claude (vía Vicente) | Rescate del esqueleto del 11-11 y actualización con el trabajo de noviembre–diciembre | Este archivo, rama `docs/esqueleto-presentacion-vicente-2026-12-05` | Pendiente: Vicente |

Se registra aquí y no en `BITACORA_PROGRESO.md` para que esta rama no choque con la rama de pacientes, que también modifica el final de la bitácora.
