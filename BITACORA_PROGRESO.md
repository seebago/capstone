# Bitácora de progreso — WellQ

Última actualización: 9 de octubre de 2026.
Estado verificado contra `origin/main` (`ccc3893` remoto; `4e70dda`
en local, pendiente de push — commits `d4a9508` y `4e70dda`), `origin/develop` (`fb4db39`, sin contenido relevante),
`origin/feature/wellq-base-de-fg-abc` (`38830fa`) y
`origin/feature/wellq-mvp-mongodb` (`5cd26c5`, MVP real MongoDB de
Sebastián — ver Novedades del 1-3 de octubre). La rama
`docs/reorientacion-movil-2026-10-03` (propuesta de pivote a app móvil
de Sebastián) sigue sin tocar `main` y sin resolverse en equipo.

Esta bitácora registra estado real y verificable. Si algo no está en el
repositorio, aquí figura como pendiente, no como hecho.

## Equipo

**Líder de equipo: Vicente López.** Designado por Karina Álvarez el 7 de
septiembre de 2026 por correo. Canaliza la información con Alloxentric y
el contacto con los líderes de otros equipos.

Integrantes: Sebastián González Garrido, Vicente López, Aron Germain Navarro.

## Estado actual

Fase de definición y documentación. **No existe código de aplicación en
este repositorio.** Lo que hay es documentación de arquitectura,
especificaciones técnicas, el banco de preguntas de levantamiento y las
evidencias académicas de Fase 1.

| Área | Estado | Nota |
|---|---|---|
| Multi-tenancy | Diseñado, no implementado | COMPARACION §4 |
| RBAC | Modelo conceptual | COMPARACION §5 |
| Feature gating | Diseñado | COMPARACION §6 |
| Auditoría | Diseñada | COMPARACION §8 |
| API de carga de exámenes | Especificada, no implementada | Especificacion_Endpoints |
| Frontend | No iniciado | Max prepara una base (ST-011) |
| Base de datos | Sin migraciones ni proyecto creado | — |
| Pruebas | No existen | — |
| CI/CD | No configurado | — |

## Documentos incorporados al repositorio

| Fecha | Documento | Autor |
|---|---|---|
| 2026-08-22 | Estructura de carpetas de evidencias por fase | Sebastián |
| 2026-09-05 | COMPARACION_ARQUITECTURAS_WELLQ.md (v0.1) | Sebastián |
| 2026-09-05 | BANCO_PREGUNTAS_TOMA_REQUERIMIENTOS.md (320 preguntas) | Sebastián |
| 2026-09-05 | EVA1_CAPSTONE_Instrucciones.md | Sebastián |
| 2026-09-07 al 09 | Documento_Maestro_Proyecto_Examenes_Medicos_WellQ.docx | Sebastián |
| 2026-09-07 al 09 | Especificacion_Endpoints_Carga_Examenes_Medicos.docx | Sebastián |
| 2026-09-07 al 09 | Especificación Técnica de Estándares Transversales y Capacidades Comerciales.docx | Sebastián |
| 2026-09-07 al 09 | WellQ_Clinical_Test_Upload_API_Specification.docx | Sebastián |
| 2026-09-10 | Guía 1.5 Definición Proyecto APT (Evidencias Grupales) | Sebastián |
| 2026-09-10 | AGENTS.md, bitácoras, README y .gitignore | Vicente, con Claude |

## Novedades del 7 al 10 de septiembre

- Reunión de levantamiento con Karina Álvarez y Max Khreimerman (7 de septiembre).
- Vicente López designado líder de equipo.
- Acceso a IA gratuita vía NVIDIA (`build.nvidia.com`, base URL
  `integrate.api.nvidia.com/v1`). Alloxentric usa DeepSeek. **Resuelve el
  costo de la IA, no su finalidad.**
- Vercel recomendado por Karina como plataforma de despliegue.
- Max prepara un backend y un frontend. Alcance sin confirmar (ST-011).
- La guía 1.5 quedó redactada y ubicada en `Fase 1/Evidencias Grupales/`,
  lo que implica tratarla como entregable grupal. DOC-001 sigue sin
  respuesta formal.

## Novedades del 21 al 25 de septiembre

- Equipo incorporado a CoreStream (código DEM_57, Vicente como
  TEAM_LEADER). Karina comunicó las fechas de los 3 hitos de Alloxentric
  (ver `BITACORA_STAKEHOLDERS.md`, sección CoreStream). HITO 1 vence el
  3 de octubre y pide "MVP con base de datos operativa".
- Karina mostró en CoreStream una priorización de 7 componentes
  ("DE-FG-ABC") para el módulo de exámenes médicos.
- Vicente solicitó a Max el modelo de datos de WellQ para alinear
  variables. Max lo compartió (`WellQ_Modelo_de_Datos.docx`).
- Se verificó `git fetch --all`: no hay commits de implementación de
  ningún integrante. Apareció `origin/develop` con dos commits
  triviales de `.gitignore`, sin código.
- Se leyeron íntegros los 6 documentos aportados (el modelo de datos de
  Max y los 4 documentos técnicos ya presentes en el repositorio desde
  el 7-09). Un sexto documento subido a la conversación
  (`DART_14_1.1...docx`) resultó pertenecer a otro equipo/proyecto de
  Alloxentric — registrado como ST-019, no se usó en el análisis.
- Esta lectura resuelve, en la práctica, ST-011 (Max no prepara un
  ejemplo: WellQ ya es un producto en producción del que este proyecto
  es un módulo) y mueve AD-01 hacia FastAPI+MongoDB+Flutter/Drift,
  pendiente de ratificación (ver `BITACORA_ARQUITECTURA.md`, ADR-006).
- Se creó `PLAN_FASES_COMPONENTES.md`: plan de fases de los componentes
  A–G acotado a los hitos de Duoc/Utem, con la Fase 1 (HITO 1)
  enfocada en el componente C (esquema) y un subconjunto mínimo de A.

## Novedades del 29-30 de septiembre — aporte de Sebastián

Sebastián publicó la rama `feature/wellq-base-de-fg-abc` (commit
`38830fa`, sobre `main`, sin tocar la rama de Vicente ni `develop`).
Verificado por Vicente con Claude: se hizo `git checkout` del commit en
un worktree aparte, se corrió `python -m unittest discover -s tests -v`
(22 pruebas, todas `ok`) y `python -m prototype.demo` (ejecuta y
devuelve JSON con `score: null` de forma intencional). El workflow de
GitHub Actions (`domain.yml`) corre exactamente esos dos comandos en
Python 3.12, así que debería quedar en verde.

**Qué construyó, en concreto:**

- Reglas de dominio en Python puro (sin framework, sin DB, sin API) para
  el componente **D** (confirmación del paciente / validación clínica:
  doble puerta, preservación de la propuesta original, rechazo de datos
  sin confirmar, aislamiento por tenant/paciente/permiso) y una
  **compuerta de elegibilidad** del componente **E** (qué marcadores
  pueden entrar a puntuación y por qué se excluyen otros — sin fórmula
  ni cálculo clínico real).
- 22 pruebas automatizadas, verificadas localmente por Claude, cubriendo
  aislamiento cruzado de tenant/paciente, permisos y feature gating,
  confirmaciones obsoletas, baja confianza, y las reglas de negocio de D/E.
- Reordenó el backlog de fases como **DE → FG → ABC** en
  `PRIORIDADES_DE_FG_ABC.md`, explícitamente sobre la tabla A–G del
  Documento Maestro y la instrucción de Karina, y citando
  `PLAN_FASES_COMPONENTES.md` (commit `37f909b`) como antecedente.
- `ARQUITECTURA_BASE.md`, ADR-007 e Informe de Avance Fase 2 (md + pdf).
- **Lo dice el propio informe, sin que haga falta que Claude lo señale**:
  "La entrega no constituye todavía un backend integrado ni una base de
  datos operativa (...) no acredita el cumplimiento del Hito 1". La
  carpeta `Fase 2/.../Base de datos/` sigue con solo un `.gitkeep`.

**Lo que falta para que HITO 1 quede realmente cumplido:** una base de
datos operativa conectada (Mongo o Postgres) que persista al menos la
confirmación de un examen de prueba y sobreviva a un reinicio. Eso
requiere cerrar primero ADR-006 / ST-016 (motor de base de datos), que
sigue sin ratificar por Karina/Max — es decir, el bloqueo no es solo de
tiempo, es también de una decisión de arquitectura pendiente.

**Riesgo de calendario registrado como ST-020** (ver
`BITACORA_STAKEHOLDERS.md`): el equipo recibió el modelo de datos y la
confirmación de que el proyecto es un módulo de WellQ existente recién
entre el 23 y el 29 de septiembre — es decir, 1 semana o menos antes del
cierre de HITO 1 (3 de octubre). El Informe de Avance de Sebastián ya
dice esto mismo con otras palabras ("no acredita el cumplimiento").

## Novedades del 30 de septiembre (tarde) — revisión de código y proceso entre fases

- Se hizo una revisión técnica línea por línea (no solo "corre y pasan
  los tests") de `domain.py` y `test_domain.py` del commit `38830fa`.
  Resultado completo en `REVISION_38830fa_wellq-base.md`: el diseño es
  sólido (inmutabilidad, denegar por `NOT_FOUND` entre tenants en vez de
  `FORBIDDEN`, auditoría sin valores clínicos, doble puerta D bien
  modelada); quedan como deuda técnica documentada, no como bloqueo: la
  anulación de discrepancia de identidad y de baja confianza no dejan
  rastro de auditoría propio, y el umbral de confianza no está
  versionado como sí lo están `scoring_version`/`catalog_version`.
- Vicente y Sebastián acordaron simular la base de datos con los
  nombres de variable del modelo real, en vez de esperar a ADR-006 para
  empezar a integrar. Se documentó en `PLAN_FASES_COMPONENTES.md` §6:
  la capa de reglas ya construida (`domain.py`) se envuelve en un
  repositorio con persistencia local real (no solo memoria), para que
  cuente como evidencia de HITO 1 sin declarar cerrado el motor
  definitivo.
- Se formalizó un checklist de "fase bien integrada" antes de pasar a
  la siguiente, y una plantilla de informe de avance para que Aron o
  Sebastián la usen cada vez que cierren un avance, y quede para
  revisión en GitHub (`PLAN_FASES_COMPONENTES.md` §6.4-6.6).

## Novedades del 30 de septiembre (noche) — persistencia, marca real y Vercel

- **Avance técnico**: se construyó `persistence/sqlite_repository.py`,
  un repositorio con persistencia real en disco sobre `prototype/domain.py`
  de Sebastián (sin modificarlo). 7 pruebas nuevas, 29 en total
  verificadas en el árbol real del repositorio (incluidas las 22 de
  Sebastián, sin cambios). Publicado en la rama nueva
  `feature/wellq-persistencia-simulada` (commits `34a26fe` y `e3dba1e`,
  este último corrige un descuido: se habían colado archivos
  `__pycache__` en el primer commit; se agregó `.gitignore` — el
  repositorio no tenía uno). Detalle en
  `Informe_Avance_Persistencia_Simulada.md`.
- **Investigación de la app WellQ real**: sitio oficial, ficha de Google
  Play, ficha de App Store y política de privacidad publicada. Hallazgo
  a comunicar al equipo: la demo de Sebastián usa tema oscuro
  verde/negro; la app real de WellQ muestra tema claro azul/blanco — no
  coinciden (ST-023). También se extrajo el marco legal UK completo que
  WellQ Ltd declara sobre sí misma (empresa registrada, ICO
  ZB953651, Art. 9(2)(h) UK GDPR, hosting Azure UK sin transferencias
  rutinarias, DCB0129 como estándar de seguridad clínica, no
  clasificados como dispositivo médico, sin ISO 27001 aún). Todo en
  `ANALISIS_WELLQ_REAL_MARCA_Y_LEGAL.md`, con fuentes.
- **Despliegue en Vercel**: Karina pidió desplegar el MVP para pruebas
  de terceros. Se confirmó contra la documentación oficial de Vercel
  que las funciones corren con sistema de archivos de solo lectura
  (salvo un `/tmp` efímero de 500 MB) — la simulación SQLite en disco
  de esta misma noche **no sirve una vez desplegada**. Se registró
  ST-021/ST-022 (urgentes) y se detalló la alternativa en
  `PLAN_FASES_COMPONENTES.md` §8: elegir ahora un motor alcanzable por
  red (MongoDB Atlas o Postgres gestionado, capa gratuita) solo para
  destrabar el despliegue, dejando ADR-006 formalmente abierto.
- **Calendario dual confirmado por Karina**: los cronogramas de Duoc y
  de Alloxentric deben cumplirse en paralelo, sin extensión — Alloxentric
  quiere ver ritmo de entrega real. Registrado como contexto en ST-020
  (ya no es solo un riesgo, es una instrucción explícita a sostener).

## Novedades del 30 de septiembre (noche) — main quedó al día con la documentación

- Vicente pidió explícitamente arreglar `main`, agregar sus propias
  evidencias y **no** mezclar todavía las ramas `feature/wellq-base-de-fg-abc`
  ni `feature/wellq-persistencia-simulada` (deben madurar y revisarse
  antes de integrarse). Esto es casi con certeza el "error" que Karina
  reportó al equipo sin detallarlo: `main` (comprobado con
  `git ls-tree -r`) no tenía `README.md`, `AGENTS.md`, ninguna bitácora,
  `PLAN_FASES_COMPONENTES.md`, `PLAN_RESGUARDO_DATOS.md`, ni las
  evidencias individuales de Fase 1 de Vicente — solo las de Sebastián y
  Aron estaban presentes.
- Antes de tocar `main` se hizo una fusión de prueba descartable (rama
  local `_merge_check_main`, nunca subida, luego eliminada) fusionando
  en orden `docs/bitacoras-y-evidencias-vicente` →
  `feature/wellq-base-de-fg-abc` → `feature/wellq-persistencia-simulada`
  para confirmar que las tres ramas son compatibles entre sí (un solo
  conflicto menor en `.gitignore`, resuelto quedándose con la versión
  más completa) y que las 29 pruebas y ambos demos siguen pasando en el
  árbol combinado. Esa fusión de prueba **no se subió a ningún lado**.
- Se actualizó `README.md` para reflejar el estado real (equipo, hitos
  CoreStream, por qué el código todavía vive en ramas `feature/*` y no
  en `main`) y se fusionó `docs/bitacoras-y-evidencias-vicente` en
  `main` sin conflictos — esto trae README, AGENTS.md, todas las
  bitácoras, los planes, el análisis de marca/legal, la revisión de
  código senior, el informe para Sebastián y las tres evidencias de
  Fase 1 de Vicente.
- Se eliminó de `main` el archivo duplicado
  `WellQ_Clinical_Test_Upload_API_Specification (1).docx` (idéntico byte
  a byte al original, mismo SHA1) — quedaba por un upload repetido.
- **Las dos ramas feature quedaron intactas a propósito**, en los mismos
  commits de siempre (`38830fa` y `e3dba1e`): no se integraron a `main`
  en esta acción. Quedan para revisión e integración posterior, per
  §6.4 de `PLAN_FASES_COMPONENTES.md`.
- Commits locales en `main`: fusión de `docs/bitacoras-y-evidencias-vicente`
  (sin historial de merge commit propio porque fue fast-forward-compatible
  con contenido nuevo) y `chore(cleanup): eliminar duplicado de
  WellQ_Clinical_Test_Upload_API_Specification.docx`. Pendiente `git push
  origin main` desde la máquina de Vicente (el shell remoto usado por
  Claude no tiene credenciales de GitHub configuradas).

## Novedades del 1-3 de octubre — MVP MongoDB de Sebastián, giro de prioridad del profesor, y entrada a Fase 2

- **Avance de Sebastián (vía Codex), rama `feature/wellq-mvp-mongodb`,
  push del 1-oct:** MVP real con FastAPI + MongoDB real (no simulado),
  basado en un documento nuevo que Max le envió (`WellQ_Modelo_de_Datos.docx`,
  mantenido fuera de Git a propósito). Aislamiento multi-tenant real vía
  schema validator de Mongo e índices únicos por `client_id`, JWT
  HS256 con expiración e issuer/audience, confirmación/validación/
  rechazo con escritura atómica, interfaz web simple de prueba. 37
  pruebas (22 de dominio + 15 de integración Mongo), CI verde. Revisado
  por Claude a nivel de código (JWT, hashing de contraseñas, índices de
  aislamiento) — sólido. Pendiente: todavía no tiene Pull Request, y
  parte del `main` viejo (anterior a la corrección del 30-09), así que
  al integrarla habrá que rebasarla sobre el `main` actual, no
  mezclarla tal cual. Intentó además alinear la interfaz visualmente
  con la app real de WellQ (ST-023) pero quedó bloqueado por un error
  de su navegador automatizado — lo dejó documentado honestamente como
  "blocked" en `design-qa.md` en vez de forzarlo.
- **Giro importante en clase (3-10):** el equipo le planteó al profesor
  la sobrecarga de sostener ambos cronogramas (Duoc + Alloxentric) en
  paralelo. El profesor respondió que **el cronograma de DuocUC es la
  prioridad** — Alloxentric no puede exigir ritmo empresarial a
  estudiantes, y lo está resolviendo internamente. Esto **reemplaza**
  la resolución del 30-09 ("ambos cronogramas en paralelo, sin
  extensión"). El equipo seguirá cumpliendo con Alloxentric, pero sin
  apuro. Actualizado en `BITACORA_STAKEHOLDERS.md` (ST-020) y
  `PLAN_FASES_COMPONENTES.md` §9.
- **Correo de Karina del 3-10** con varios pedidos concretos, registrados
  como ST-024 a ST-026 en `BITACORA_STAKEHOLDERS.md`: fecha estimada del
  MVP (formulario — el equipo acordó responder con una fecha realista
  cerca de fin de semestre, según el cronograma de clases, sin presión),
  documento de Gap Analysis tras mostrar el MVP (nombre de archivo
  `ID EQUIPO_NOMBRE PROYECTO_FECHA`), enlace de Vercel en la
  descripción/fijado del WhatsApp del equipo una vez desplegado.
  También: CoreStream con intermitencias por migración (hoy 18:00 a
  lunes mediodía — no usar la plataforma en esa ventana) y la lista fija
  de documentación para HITO 3 (manuales de usuario/admin/desarrollo,
  diagrama de BD físico, lista de endpoints, motor de logs) — ambos
  registrados en `BITACORA_STAKEHOLDERS.md` y `PLAN_FASES_COMPONENTES.md` §11.
- **Entramos a Fase 2 de DuocUC.** Recién ahora corresponde abordar
  diseño e interfaz (coincide con el intento de Sebastián de alinear la
  paleta visual). Checklist completo de los documentos nuevos que pide
  la guía (IEEE 830/HU, diagramas de casos de uso/clases/actividad,
  modelo de BD, mockups, plan/casos/resultados de pruebas,
  documentación de metodología, actas de reunión, plan del proyecto) en
  `PLAN_FASES_COMPONENTES.md` §10. Confirmado con Vicente: WellQ **no**
  es un emprendimiento del equipo (es una rama de un producto existente
  de Alloxentric), así que no corresponde agregar un Business Model
  Canvas.
- **Orden de GitHub:** el profesor avisó que el formato de entregas
  individuales no se entendía bien — debían nombrarse
  `Apellido_Nombre_X.X_APT122...` y solo Vicente cumplía. Aron ya
  corrigió sus archivos 1.1/1.2 (renombrados) y subió 1.3 con el
  formato correcto, todo el 3-10. **Falta que Sebastián renombre sus
  evidencias de Fase 1** (hoy tienen el nombre al final, no al inicio).
  Sebastián también subió el archivo grupal 1.4 de Fase 1 (que el
  equipo debía generar por su cuenta, no el docente) y una presentación
  PDF de la Evaluación 1.

## Novedades del 5 de octubre — reunión con Karina: fecha de entrega y despliegue continuo

- **Fecha de entrega final del MVP acordada**: entre semana 12 y semana
  15 del calendario de Duoc (aprox. 9-nov a 6-dic-2026, coincide con la
  ventana de HITO 3 — confirmar fechas exactas). Resuelve ST-024.
- **Matiz importante sobre el giro de prioridad del 3-10**: priorizar el
  cronograma de Duoc fija la fecha de entrega *final*, pero Karina fue
  enfática en que el despliegue para testing de Alloxentric **no puede
  esperar** — necesitan poder probar cada funcionalidad a medida que se
  construye, de forma continua, no solo al cierre. Actualizado en
  `PLAN_FASES_COMPONENTES.md` §9 y `BITACORA_STAKEHOLDERS.md`
  (ST-020/021/024).
- **Ngrok autorizado explícitamente por Karina** como alternativa si
  Vercel no resulta viable esta semana. Esto destraba el testing
  inmediato sin depender de resolver ADR-006 ni de tener un motor de
  base de datos en la nube: un túnel Ngrok hacia el MongoDB local del
  MVP de Sebastián (`feature/wellq-mvp-mongodb`, ya probado con 37+
  pruebas) cumpliría el pedido de "testeable ya" esta misma semana.
- **Sigue sin resolverse** la propuesta de pivote a app móvil +
  prediagnóstico de Sebastián (rama `docs/reorientacion-movil-2026-10-03`,
  ver Novedades del 1-3 de octubre). Esto es más urgente ahora: si el
  equipo decide pausar el MVP actual, hay que decidir primero qué se
  despliega para cumplir con el pedido de testing continuo de Karina.

## Novedades del 6 de octubre — bloqueo de cupo en Codex, avance en documentación de Fase 2

- **Sebastián sin cupo en Codex** para continuar hoy (menos del 10% de
  su cupo semanal) y por lo tanto no puede levantar la demo + Ngrok
  para el despliegue continuo que pidió Karina (ver Novedades del
  5-oct). Lo retoma mañana. Esto es un riesgo de capacidad nuevo: el
  despliegue para testing depende de una herramienta con cupo limitado
  de un solo integrante — a evaluar si conviene documentar el
  procedimiento de `start-demo.ps1` + `ngrok http 8765` para que
  cualquiera del equipo con acceso a un Windows pueda ejecutarlo, no
  solo Sebastián.
- **Mientras tanto, se adelantó documentación de Fase 2 que no depende
  del despliegue**: se organizó la estructura de carpetas de
  `Fase 2/` en GitHub (README con nomenclatura y checklist, commit
  `d4a9508`) y se generaron, a partir del código real del MVP
  (`feature/wellq-mvp-mongodb`, no inventados):
  - Diagrama de casos de uso (9 casos de uso, roles `patient`/`clinician`
    tal como están definidos en `mvp/security.py`).
  - Diagrama de actividad del flujo "Confirmar extracción" (UC-04),
    con las reglas de negocio reales de `prototype/domain.py:transition()`.
  - Diagrama de estados complementario del ciclo de vida de una
    extracción clínica.
  Todo en `Fase 2/Evidencias Proyecto/Evidencias de documentación/arquitectura/`
  (commit `4e70dda`), con las fuentes `.mmd` versionadas para poder
  regenerarlos si el código del MVP cambia.
- Explícitamente no se incorporó la propuesta de pivote a app móvil +
  prediagnóstico a estos diagramas — el equipo aún no la ha conversado
  (confirmado por Vicente).

## Novedades del 9 de octubre — Sebastian publico Vercel+Atlas (permanente) y Ngrok, pero con un giro de producto y un riesgo nuevo

- **Sebastian retomo el trabajo** tras 6 dias sin actividad en GitHub (ultimo commit visible: 3-oct).
  Abrio la PR #4 (`docs/exam-recognition-ai-2026-10-09`), puramente documental.
- **El producto cambio de flujo**: ya no es el MVP de marcadores sinteticos
  (`demo_marker_a/b`, confirmar/validar) que documentamos el 6-7 de octubre. Ahora es
  "subir examen en PDF -> el backend deriva el clinico vinculado por `care_team_links` ->
  lectura deterministica local del PDF (sin OCR/IA todavia) -> comparacion con referencias ->
  confirmacion/validacion profesional", con visor PDF.js mostrando el original junto a la
  lectura extraida. Consistente con la direccion de pivote que propuso el 3-10
  (`PLAN_RECONOCIMIENTO_EXAMENES_IA.md`), pero *sin* OCR ni IA activados aun — ST-004 sigue
  respetado explicitamente en su propio documento.
- **Buena noticia grande**: ademas del tunel Ngrok temporal
  (`https://cloud-stream-thing.ngrok-free.dev`), Sebastian dejo un **despliegue permanente**
  en Vercel + MongoDB Atlas (`https://wellq-mvp.vercel.app`, cluster `wellq-demo` free tier en
  Sao Paulo), verificado con `/api/health` respondiendo OK y un recorrido completo por Chromium
  (ES/EN, claro/oscuro, movil 390px, sin errores). Esto resuelve de facto ST-021/022 — ya no
  depende de que su computador este prendido.
- **Riesgo nuevo y urgente (ST-028)**: el codigo que corre en Vercel y Ngrok **no esta en
  GitHub** — se desplego desde una rama local (`feature/wellq-evaluation-deploy`) que nunca se
  publico al repositorio remoto. Solo la documentacion (PR #4) es revisable desde aqui. Hay que
  pedirle que suba esa rama cuanto antes.
- **Nota de seguridad menor**: la red de MongoDB Atlas quedo abierta a `0.0.0.0/0` — aceptable
  para una base 100% sintetica de demo, pero no debe repetirse si alguna vez se maneja un dato
  real.
- **Pendiente de decidir con el equipo**: nuestros diagramas de casos de uso/actividad/clases y
  los mockups del 6-7 de octubre describen el flujo anterior (marcadores sinteticos), no este
  nuevo flujo de carga de PDF. Hay que decidir si se actualizan para reflejar el nuevo rumbo o
  se mantienen como registro del MVP base mientras se valida el pivote.

## Pendiente

- **Decidir qué se despliega esta semana para testing continuo de
  Alloxentric** (Vercel o Ngrok, ver Novedades del 5-10) — no puede
  esperar a resolver el pivote de Sebastián ni ADR-006.
- **Falta que Sebastián renombre sus evidencias individuales de Fase 1**
  al formato `Apellido_Nombre_X.X_APT122...` (ver DOC-004 en
  `BITACORA_STAKEHOLDERS.md`).
- Definir con el equipo la fecha exacta a comprometer en el formulario
  de Karina (ST-024) y el nombre exacto del proyecto para el archivo de
  Gap Analysis (ST-025).
- **Vicente no figura en los antecedentes personales de la guía 1.5.**
  La tabla registra solo a Sebastián González y Aron Germain, con un solo
  RUT. Debe corregirse antes de la entrega del 12 de septiembre.
- Evidencia 1.3 de Vicente: no puede completarse hasta que la guía 1.5
  esté cerrada, porque autoevalúa ese informe.
- Abstract en español e inglés, conclusiones individuales y reflexión en
  inglés (exigidos por la pauta de EVA1).
- Documento IEEE 830, historias de usuario, ERD y diagramas.
- Vaciar las respuestas de la reunión del 7 de septiembre en
  `BITACORA_STAKEHOLDERS.md`.

## Bloqueos

| # | Bloqueo | Depende de | Impacto |
|---|---|---|---|
| B1 | Alcance del backend/frontend de Max | Max | No conviene escribir código antes de saberlo |
| B2 | Stack real del proyecto: la arquitectura v0.1 y el plan de trabajo de la 1.5 se contradicen | Equipo | Ver AD-01 en la bitácora de arquitectura |
| B3 | Alcance real de la IA | Alloxentric | El acceso técnico existe; falta la finalidad aprobada |
| B4 | Fase 1 individual o grupal | Karina | Afecta el entregable del 12 de septiembre |
| B5 | Infraestructura y quién paga | Karina / Max | Define hosting y ubicación de la base de datos |

## Evidencias individuales — Fase 1

| Evidencia | Sebastián | Vicente | Aron |
|---|---|---|---|
| 1.1 Autoevaluación de competencias | Entregada (nombre pendiente de corregir) | Entregada | Entregada (corregida 3-10) |
| 1.2 Diario de reflexión | Entregada (nombre pendiente de corregir) | Entregada | Entregada (corregida 3-10) |
| 1.3 Autoevaluación Definición Proyecto APT | Entregada (nombre pendiente de corregir) | Entregada | Entregada (3-10) |
| 1.4 Formativa (Evidencia Grupal) | Entregada (3-10, por Sebastián) | — | — |

Convención de nombres acordada, para que ordenen por número de evidencia:

```
Apellido_Nombre_1.1_APT122_AutoevaluacionCompetenciasFase1.docx
```

## Registro de aportes de IA

Cada intervención de una IA se registra aquí antes de integrarse. Una IA
no valida su propio trabajo: la columna «Validado por» la firma un
integrante humano. El protocolo completo está en `AGENTS.md`.

| Fecha | Herramienta | Aporte | Evidencia | Validado por | Estado |
|---|---|---|---|---|---|
| 2026-09-05 | ChatGPT + Gemini (vía Sebastián) | Arquitectura v0.1 y banco de 320 preguntas | commit 9fcc830 | Pendiente | Por revisar |
| 2026-09-05 | Claude (vía Vicente) | Auditoría inicial del repositorio | Esta bitácora | Vicente | Validado |
| 2026-09-07 | Claude (vía Vicente) | Guion de la reunión de requerimientos | — | Vicente | Validado |
| 2026-09-07 al 09 | Sin declarar (vía Sebastián) | Documento maestro, especificaciones de endpoints y estándares | commits cf60388 a 4b56276 | Pendiente | Por revisar |
| 2026-09-10 | Claude (vía Vicente) | Evidencias 1.1 y 1.2 de Vicente, AGENTS.md y bitácoras | commit 92ca76c | Vicente | Validado |
| 2026-09-11 | Claude (vía Vicente) | Evidencia 1.3 y registro de las respuestas de Karina | commits 2c64da7 y siguiente | Vicente | En revisión |
| 2026-09-25 | Claude (vía Vicente) | Análisis de los 6 documentos subidos, verificación de git, `PLAN_FASES_COMPONENTES.md`, actualización de AD-01/ST-011 y registro de ST-016 a ST-019 | Este commit | Vicente | Pendiente |
| 2026-09-29/30 | Codex (vía Sebastián) | Base de dominio D/E, 22 pruebas, workflow CI, `PRIORIDADES_DE_FG_ABC.md`, ADR-007, Informe de Avance Fase 2 | rama `feature/wellq-base-de-fg-abc`, commit `38830fa` | Verificado por Vicente con Claude (pruebas re-ejecutadas, ok); validación humana de fondo pendiente | En revisión |
| 2026-09-30 (noche) | Claude (vía Vicente) | Repositorio SQLite con persistencia real sobre domain.py, 7 pruebas nuevas; investigación de marca/legal de WellQ real; análisis de la restricción de Vercel y ST-021/022 | rama `feature/wellq-persistencia-simulada`, commits `34a26fe`/`e3dba1e` | Pendiente de revisión por Sebastián/Aron antes de integrar | En revisión |
| 2026-09-30 (noche) | Claude (vía Vicente) | Informe para Sebastián (interfaz/privacidad/Vercel), subida a GitHub; auditoría completa de `main` (sin secretos, sin binarios grandes, CI verde) y corrección: README actualizado + fusión de `docs/bitacoras-y-evidencias-vicente` en `main` + eliminación de archivo duplicado. Ramas feature dejadas intencionalmente sin integrar | `main`, commits `7fc7e1c`/`8d53031`, pusheados | Vicente | Validado |
| 2026-10-01 | Codex (vía Sebastián) | MVP real FastAPI + MongoDB, JWT, aislamiento multi-tenant, 37 pruebas, interfaz web de prueba | rama `feature/wellq-mvp-mongodb`, commit `87b272d`/`5cd26c5` | Revisado por Claude a nivel de código (sólido); validación humana de fondo y PR pendientes | En revisión |
| 2026-10-03 | Claude (vía Vicente) | Registro del giro de prioridad (cronograma Duoc), de los pedidos del correo de Karina (ST-024 a 026), del checklist de documentos de Fase 2 y HITO 3, y del estado de la nomenclatura de evidencias | `BITACORA_STAKEHOLDERS.md`, `BITACORA_PROGRESO.md`, `PLAN_FASES_COMPONENTES.md` | Vicente | Pendiente |

## Oportunidades de mejora detectadas

**OM-01 — Documentación que describe un repositorio que no existe.**
`COMPARACION_ARQUITECTURAS_WELLQ.md` §13 afirma que la entrega se hizo
desde la rama `docs/contenido-extra-wellq` hacia una carpeta
`contenido extra/` mediante Pull Request. Verificado contra `git log`: no
existe esa rama, no existe esa carpeta y no hubo Pull Request. Los
archivos están en la raíz y se subieron por la interfaz web de GitHub.

Regla adoptada: toda afirmación sobre el estado del repositorio se
verifica contra `git log` antes de integrarse.

**OM-02 — Trabajo que existe pero que el repositorio no ve.**
El 7 de septiembre se reportó un documento con preguntas que no estaba en
`origin/main` ni en ninguna rama ni PR. Karina también menciona en su
correo que compartió información por WhatsApp antes de oficializarla.

Regla adoptada: lo que se comparte por canal informal se sube al
repositorio o se registra en la bitácora el mismo día.

**OM-03 — Documentos de IA sin trazabilidad de origen.**
Entre el 7 y el 10 de septiembre se incorporaron varios documentos
técnicos extensos sin registro de qué herramienta los generó ni quién
validó su contenido. No se cuestiona su calidad: el problema es que no se
puede reconstruir cómo se llegó a esas decisiones.

Regla adoptada: todo documento generado con asistencia de IA se registra
en el registro de aportes antes de integrarse.

## Próximos pasos

> Actualizado 03-10-2026 tras el giro de prioridad hacia el cronograma
> de DuocUC — ver Novedades del 1-3 de octubre. El orden ya no está
> forzado por el vencimiento de HITO 1 de Alloxentric.

1. **Sebastián**: renombrar sus evidencias individuales de Fase 1 al
   formato `Apellido_Nombre_X.X_APT122...` (DOC-004).
2. Fijar con el equipo la fecha a comprometer en el formulario de
   Karina (ST-024) y el nombre exacto del proyecto para el documento de
   Gap Analysis (ST-025), y enviarlos.
3. Empezar los documentos de Fase 2 (`PLAN_FASES_COMPONENTES.md` §10):
   priorizar IEEE 830/Historias de Usuario y el modelo de BD (conceptual,
   aunque ADR-006 no esté ratificado), ya que son base para los
   diagramas de clases/casos de uso/actividad y para los mockups.
4. Documentar honestamente el proceso de trabajo real del equipo
   (reuniones espontáneas por los horarios de cada uno) en vez de
   simular ceremonias SCRUM que no ocurrieron — ver nota de agenda en
   `PLAN_FASES_COMPONENTES.md` §10.
5. Revisar a nivel senior y con pruebas re-ejecutadas el MVP MongoDB de
   Sebastián (rama `feature/wellq-mvp-mongodb`) antes de abrir su Pull
   Request, y planear el rebase sobre el `main` ya corregido.
6. Ratificar con Karina (y, si es posible, Max) el motor de base de
   datos definitivo (ADR-006, ST-016/022) — de facto encaminado a
   MongoDB por el MVP de Sebastián, falta la ratificación formal.
7. Aclarar con Karina el significado de «DE-FG-ABC» (ST-017) y el
   alcance exacto esperado para HITO 1 (ST-018) — ya sin la urgencia
   de antes, pero sigue sin responderse.
8. Confirmar si `DART_14_1.1...docx` fue un error de navegación en
   CoreStream (ST-019).
9. Una vez haya despliegue real en Vercel, poner el enlace (y
   usuario/contraseña si aplica) en la descripción y el chat fijado del
   WhatsApp del equipo (ST-026).
10. Registrar en CoreStream (equipo DEM_57) el avance a medida que se
    complete, no solo en este repositorio — recordar que CoreStream
    tendrá intermitencias hasta el lunes mediodía.

## Aporte local del 8 de octubre — integración y preparación de evaluación

Main verificado en 7e9094f; MVP remoto 5cd26c5, PR #2 abierto sobre la base de dominio.
La rama local feature/wellq-evaluation-deploy reúne ambas líneas sin modificar main.
38 pruebas y 15 subpruebas aprobadas contra MongoDB real, incluyendo protección de hosts
configurable. Evidencia y bloqueos en Fase 2/Evidencias Proyecto/Evidencias de documentación/
pruebas/REVISION_DESPLIEGUE_2026-10-08.md. Sin push, PR nuevo ni despliegue público.

| Fecha | Herramienta | Aporte | Evidencia | Validado por | Estado |
|---|---|---|---|---|---|
| 2026-10-08 | Codex vía Sebastián | Reunir main y MVP, pruebas reales, preparar Vercel y guía temporal ngrok | rama feature/wellq-evaluation-deploy y revisión 2026-10-08 | Pendiente de integrante humano | Local; publicación requiere autorización |

## Ajuste solicitado del 8 de octubre — archivo del paciente y ngrok

Solicitud directa de Sebastián: paciente solo sube examen, destinatario derivado del vínculo
backend/BD. Implementado en la rama local feature/wellq-evaluation-deploy: PDF/PNG/JPEG,
recepción automática por clínico, validación backend, JWT/tenant/features, auditoría de carga.
50 pruebas + 15 subpruebas y navegador aprobados. ST-027 no se declara cerrado: falta
administración de vínculos. Ngrok instalado, intento ERR_NGROK_4018; pendiente token del usuario.

| Fecha | Herramienta | Aporte | Evidencia | Validado por | Estado |
|---|---|---|---|---|---|
| 2026-10-08 | Codex vía Sebastián | Carga de archivo y enrutamiento por vínculo; asistente privado de ngrok | FLUJO_ARCHIVOS_NGROK_2026-10-08.md, uploads-2026-10-08.*, capturas | Pendiente humano | Local; túnel pendiente de autenticación |

## Entrada de demo por dos botones — 8 de octubre

Por solicitud directa de Sebastián se reemplazó el formulario de correo/contraseña por
Entrar como paciente y Entrar como profesional, con personas ficticias Alpha. Sin autenticación
de identidad real para evaluar; se mantienen contextos/roles y tenant en backend. 52 pruebas
y 15 subpruebas, navegador de carga/descarga/cambio de perfil, idiomas/temas/móvil aprobados.

| Fecha | Herramienta | Aporte | Evidencia | Validado por | Estado |
|---|---|---|---|---|---|
| 2026-10-08 | Codex vía Sebastián | Entrada demo sin clave con perfiles sintéticos fijos | PERFILES_SIN_CLAVE_2026-10-08.md y profiles-2026-10-08.* | Pendiente humano | Local; ngrok pendiente de token |

## Revisión profesional de archivos — 8 de octubre

Solicitud de Sebastián: confirmar/validar/marcar con error en archivos recibidos. Implementado
con transiciones verificadas en backend, revisión atómica, idempotencia, auditoría y motivo
obligatorio de error visible al paciente. Conserva documentos existentes y originales.
57 pruebas + 15 subpruebas y ensayo de navegador aprobados. Sin push ni despliegue público.

| Fecha | Herramienta | Aporte | Evidencia | Validado por | Estado |
|---|---|---|---|---|---|
| 2026-10-08 | Codex vía Sebastián | Revisión del profesional con estados e historial | REVISION_PROFESIONAL_ARCHIVOS_2026-10-08.md y review-2026-10-08.* | Pendiente humano | Local |


## 8 de octubre — lectura local de rangos en archivos

A petición del usuario se agregó Revisar examen con ventana, fuente/página y comparación aritmética exclusivamente contra referencias escritas en PDF de texto con formato explícito. Incluye PDF kinesiológico ficticio descargable con referencias inventadas para QA. No diagnóstico, OCR, catálogo clínico ni inferencia externa. Conserva vínculo paciente-clínico, tenant, permiso, feature gating, bytes originales, revisión manual e i18n. Última lectura y auditoría persistidas. 61 pruebas y 15 subpruebas aprobadas, recorrido Chromium y capturas en pruebas/ranges-2026-10-08. Local; sin push.

| Aporte IA | Evidencia | Validación humana |
|---|---|---|
| Codex: lectura local conservadora y modal de referencias; PDF de prueba | mvp/range_review.py, tests/test_ranges.py, pruebas/ranges-2026-10-08 | Pendiente integrante humano |


## 9 octubre — revisión y archivo original lado a lado

Por solicitud de Sebastián, resultados en tarjetas verticales junto al documento completo con visor PDF.js local, navegación por páginas, descarga y vista móvil apilada. Bytes obtenidos con permisos existentes; no añade inferencia clínica. Chromium muestra contenido real en canvas, recorrido de dos páginas, idiomas/temas/móvil; 62 pruebas + 15 subpruebas aprobadas. Evidencias en pruebas/viewer-2026-10-09. Local, sin push.

| Aporte IA | Evidencia | Validación humana |
|---|---|---|
| Codex: columnas de resultados/archivo, visor local y comprobaciones | mvp/static/app.js, vendor/pdfjs/PROVENANCE.md, pruebas/viewer-2026-10-09 | Pendiente integrante humano |


## 9 octubre — plan de reconocimiento y publicación solicitada

Sebastián autoriza subir documento y cambios a GitHub para revisión y compartir demo con ngrok. PLAN_RECONOCIMIENTO_EXAMENES_IA.md registra futuro catálogo, extracción/OCR/IA, fuentes, evaluación y decisión clínica pendiente. Sin integración de IA. Preflight local MongoDB/app OK; ngrok sin configuración de token en rutas estándar y .runtime. No se declara enlace público hasta verificarlo.

| Aporte IA | Evidencia | Validación humana |
|---|---|---|
| Codex: plan de reconocimiento de formatos, IA y evaluación | PLAN_RECONOCIMIENTO_EXAMENES_IA.md | Pendiente integrante humano |


## 9 octubre — túnel ngrok real verificado

Tras configurar authtoken por parte del usuario, se abrió https://cloud-stream-thing.ngrok-free.dev hacia app local 8765 con rewrite e inspect=false. Health MongoDB OK y recorrido Chromium público de carga/lectura/PDF dos páginas/idiomas/temas/móvil aprobado, sin errores JS. Evidencias pruebas/ngrok-2026-10-09. Depende de procesos/equipo encendidos; demo sintética sin autenticación humana. Secretos permanecen ignorados. PR documental #4 subida con conexión seebago; push de código rechazado para cuenta local sgonzalezg1229-star, permanece pendiente.

| Aporte IA | Evidencia | Validación humana |
|---|---|---|
| Codex: apertura de túnel autorizado y ensayo público | pruebas/ngrok-2026-10-09/PUBLICACION_VERIFICADA.md | Pendiente integrante humano |


## 9 octubre — preparación para alojamiento permanente

Usuario solicita que demo funcione con computador apagado. Verificado: sin sesión CLI Vercel ni Atlas configurados; usuario confirma que necesita crear ambas cuentas. Páginas de registro abiertas para que complete credenciales/términos. Entrypoint FastAPI existente compatible con documentación Vercel/lifespan. .vercelignore excluye runtime/secrets de upload, vercel.json duración 60s, estado actualizado en DEPLOYMENT.md. No URL cloud ni recursos de pago creados. Red Atlas, build real, permisos/arranque/instancias/persistencia requieren verificación cuando existan cuentas.

| Aporte IA | Evidencia | Validación humana |
|---|---|---|
| Codex: preparación de publicación permanente y exclusión de secretos | .vercelignore, vercel.json, DEPLOYMENT.md | Pendiente integrante humano |

## 9 octubre — alojamiento Vercel + Atlas verificado

Por autorización de Sebastián se crearon Vercel wellq-mvp (Hobby) y Atlas wellq-demo (Free, Sao Paulo), usuario readWrite limitado a wellq_demo_evaluation y red universal autorizada para el entorno sintético. URL pública https://wellq-mvp.vercel.app comprobada sin sesión: salud MongoDB, UI y módulo visor 200. Chromium público aprobó carga paciente → recepción profesional vinculado → lectura y PDF dos páginas, ES/EN, temas/móvil sin errores. Evidencias pruebas/vercel-2026-10-09. Dependencias fijadas directas para el parser cloud y excepción build para conservar módulos PDF.js. Sin datos reales, inferencia clínica ni merge a main; enlace cloud independiente del PC. Integración Git automática no configurada.

| Aporte IA | Evidencia | Validación humana |
|---|---|---|
| Codex: publicación autorizada, ajustes empaquetado y QA externo | pruebas/vercel-2026-10-09/PUBLICACION_VERIFICADA.md | Pendiente integrante humano |

## Correcciones T-02/T-03 y publicación T-01 — 9 octubre

Codex toma las tres tareas de ejecución tras autorización directa de Sebastián. Integrado origin/main preservando la resolución de ST-021 de Vicente y el alcance local de ST-004; sin merge remoto a main. Resumen, filtros, búsqueda e historial ahora usan exam-documents. Visibilidad de selección/dashboard centralizada según perfil. El caso reportado de superposición no se reprodujo en las seis alternancias verificadas con esta versión; no se atribuye una causa no demostrada. 62 pruebas + 15 subpruebas backend y Chromium local aprobado: alternancias sin pantallas simultáneamente visibles, contadores exactos respecto del API tras confirmar/validar, historial y filtros, ES/EN y móvil. Evidencias pruebas/dashboard-2026-10-09. Publicación de código y actualización cloud en curso. T-04 sigue a cargo de Vicente/Claude.

| Aporte IA | Evidencia | Validación humana |
|---|---|---|
| Codex: adaptar dashboard a documentos y sincronizar pantallas de perfil | scripts/browser_document_dashboard.py; pruebas/dashboard-2026-10-09 | Pendiente integrante humano |

### Publicación real de T-01 y QA cloud de T-02/T-03

La cuenta seebago autenticada por Git Credential Manager permitió publicar feature/wellq-evaluation-deploy en GitHub con push normal, conservando commits locales y merge de origin/main (sin alterar main remoto). Dashboard nuevo publicado en Vercel dpl_8V6fB8j9gRviZzKpVGzFXb8zkF1Z desde 11737b8. El ensayo scripts/browser_document_dashboard.py se repitió con WELLQ_QA_URL=https://wellq-mvp.vercel.app/: aprobado. public-browser.json y public-professional-dashboard.png registran prueba externa. T-01/T-02/T-03 quedan listas para revisión humana, no cerradas por IA. Sebastián autorizó expresamente publicar las actualizaciones de coordinación y stakeholders tras rechazo inicial de revisión automática; secretos/runtime permanecen excluidos. Integración Git→Vercel automática aún no configurada.


## 24 de octubre de 2026 — cierre documentado de aporte Sebastián, informe final Fase 2

- Se recuperó el MVP sintético del PR #5 cerrado sin merge mediante el PR #8. GitHub informó merge **exitoso** a `main` (`1934056bc4a4feddcd6f284306ec773012097b1d`). Los workflows de dominio e integración MongoDB del commit de la PR se observaron completados en `success`. Esto no demuestra validación clínica ni una revisión humana independiente de cada cambio.
- El PR #7 quedó también fusionado a `main` (`1f5ecce2771819c865a7c4898ffcfb8f5fb5e6d3`), con respuestas personales de Sebastián, incluyendo reflexión traducida al inglés y fuentes del aporte. Falta ratificación de sus opiniones personales por el autor y consolidación en el informe grupal.
- Se preservaron intactos los `.docx` 2.1 individual y 2.4 grupal, ya presentes en `main` con SHA iguales a los del PR #6; no se fusionó dos veces ni se sobreescribieron cambios de Aron.
- El 2.4 grupal tiene corte declarado al 10-10 y conserva afirmaciones históricas sobre pendientes que se resolvieron después. Se añadió anexo factual para el 24-10, sin modificar retrospectivamente el documento.
- **Carrera:** Ingeniería en Informática. La lectura del XML del 2.4 no detectó una carrera errónea; el encabezado del Word 2.1 todavía no pudo verificarse íntegramente por límites de acceso al archivo binario. No se declara corregido.
- La rama del borrador final grupal de Vicente no era accesible en el repositorio durante esta revisión; se agregó material complementario y guion de exposición, pero no se simula la aprobación del informe 2.6/2.7 ni se inventan las reflexiones de Aron/Vicente.
- El despliegue histórico Vercel+Atlas fue verificado el 9-10 según actas, pero la comprobación de disponibilidad actual por URL falló desde el entorno de revisión, así que **no se afirma disponibilidad actual**.

| Fecha | Herramienta | Aporte | Evidencia | Validado por | Estado |
|---|---|---|---|---|---|
| 2026-10-24 | ChatGPT vía Sebastián | Auditoría de PR #5/#6, recuperación PR #8, reflexión PR #7, anexo de evidencia 2.6, guía de presentación y control de carrera | PR #7, PR #8, `ANEXO_SEBA_2.6_VERIFICACION_2026-10-24.md`, `GUION_EXPOSICION_20_MIN_FASE2_2026-10-24.md` | Pendiente integrante humano / equipo | Código y respuestas integrados, documentación complementaria en revisión |

## 30 de noviembre de 2026 — reinicio del trabajo (frente Vicente) tras la defensa del 21-11

- Sebastián envió el prompt de coordinación para el sprint hacia la demo del 9-12 y la defensa del 12-12. Base acordada: el MVP **FastAPI + MongoDB** de `main` (`Fase 2/.../wellq-base`), no el prototipo React/Node usado para la defensa de Fase 2 (ese queda solo como referencia visual).
- Auditoría previa a implementar (regla del proyecto): se leyó `AGENTS.md`, `BITACORA_PROGRESO.md`, `BITACORA_STAKEHOLDERS.md` y `BITACORA_ARQUITECTURA.md` vigentes en `main`, y se revisaron las ramas remotas. Se confirmó que `origin/Vicente` es una rama personal vieja y desalineada (borraría 569 archivos de `wellq-base` si se usara como base) — **no se usó**; se partió limpio desde `origin/main`.
- Se confirmó en el código (`mvp/app.py`, `mvp/database.py`, `mvp/security.py`) el hallazgo ya registrado como **ST-027**: no existe endpoint para crear pacientes ni para asignar `care_team_links` — solo datos sembrados a mano. Tampoco existen los roles `operator`/`admin` que pide el alcance acordado con Sebastián (solo `patient`/`clinician`).
- Primer entregable (lo que pide el método de trabajo compartido de Sebastián: "Vicente publica primero el contrato de API"): `wellq-base/docs/CONTRATO_API_PACIENTES_EXAMENES.md`, con roles nuevos (`operator`, `admin`), endpoints de alta/búsqueda/lectura de pacientes, asignación paciente-clínico (cierra ST-027), extensión de exámenes con `origin`/`origin_center`/autor, convención de errores, y pruebas prioritarias de aislamiento multi-tenant. Es una **propuesta para revisión del equipo**, no implementación — así queda explícito en el propio documento.
- Commit `769f754` en rama `feature/patients-care-team-contract-2026-11-30` (partida de `origin/main`, vía worktree `.worktrees/patients-contract` para no arrastrar cambios sueltos sin commitear que había en el checkout principal). Push pendiente — debe hacerlo Vicente desde su propio Terminal.
- **Quedó en stash** (no perdido, pero pendiente de revisar) un conjunto de cambios sueltos sin commitear que había en el checkout principal antes de este trabajo (`.gitignore`, `BITACORA_STAKEHOLDERS.md`, `README.md`, `Fase 2/README.md`) — mensaje `wip-pendiente-antes-de-branch-vicente-2026-11-30`, recuperable con `git stash list` / `git stash pop` en el checkout principal.
- Pendiente inmediato: implementar los endpoints del contrato (alta/búsqueda de pacientes, `care_team_links`, extensión de `exam_documents`), con pruebas de aislamiento, antes del hito del 3-12 (contrato visible + pantallas navegables con datos ficticios).

| Fecha | Herramienta | Aporte | Evidencia | Validado por | Estado |
|---|---|---|---|---|---|
| 2026-11-30 | Claude (vía Vicente) | Auditoría de `wellq-base` contra ST-027, propuesta de contrato de API para pacientes/asignación/exámenes | `feature/patients-care-team-contract-2026-11-30` (commit `769f754`), `wellq-base/docs/CONTRATO_API_PACIENTES_EXAMENES.md` | Pendiente equipo (Sebastián/Aron) | Propuesta publicada, implementación pendiente |

## 30 de noviembre de 2026 (tarde) — implementación del contrato de pacientes y asignación (frente Vicente)

Rama: `feature/patients-care-team-contract-2026-11-30`, la misma de la propuesta, partida de `origin/main`. Código en `Fase 2/.../wellq-base/mvp/`. No se tocó la lógica de las rutas existentes ni otras carpetas.

**Antes de empezar:**
- El worktree `.worktrees/patients-contract` venía con rutas de otro entorno (`/sessions/...`). Se arregló con `git worktree repair`, que solo reescribe los enlaces y no toca archivos ni ramas.
- Se leyeron `AGENTS.md`, las tres bitácoras y el contrato.
- Línea base: **62 pruebas OK** contra MongoDB local real (puerto 27018, sin mocks).
- El stash `wip-pendiente-antes-de-branch-vicente-2026-11-30` del checkout principal **no se tocó**.

**Implementado (un commit por punto, la suite completa corrida después de cada uno):**

1. **Roles `operator` y `admin`** con los permisos exactos de la sección 1 del contrato, más los permisos nuevos del clínico. Admin y operador no tienen alcance en las rutas existentes de exámenes (403). Se sembraron usuarios sintéticos `admin.{alpha,beta}` y `operator.{alpha,beta}`. (`c6d2d6e`)
2. **`POST /api/v1/patients`** (solo admin):
   - El `client_id` sale del JWT, el `_id` es UUID y se guarda con la forma vigente de `patients`.
   - 409 `PATIENT_ALREADY_EXISTS` por el índice único `(client_id, patient_id)`.
   - Auditoría en `security_events`.
   - (`8af8abd`)
3. **`GET /api/v1/patients?query=`** (admin y operador): ruta nueva, y `GET /api/patients` del clínico no se tocó. La búsqueda es por palabras, escapada (sin inyección de regex), y `?client_id=` da 422. (`c7c40c9`)
4. **`GET /api/v1/patients/{patient_id}`** con **404 unificado**: el mismo `PATIENT_NOT_FOUND` si no existe, si es de otro tenant o si el clínico no tiene vínculo. (`16bfe12`)
5. **`POST /api/v1/care-team-links`** (solo admin), **cierra ST-027**:
   - 404 `PATIENT_NOT_FOUND`/`CLINICIAN_NOT_FOUND` y 409 `LINK_ALREADY_EXISTS` por el índice único existente.
   - El `clinic_id` sale del registro del clínico.
   - (`7cf2d70`)
6. **`GET /api/v1/care-team-links`** con filtros `patient_id` y `clinician_id` (admin). (`d2469cd`)
7. **Exámenes con origen:**
   - `CreateExamDocumentV2`, con el validador del contrato.
   - Ruta nueva `POST /api/v1/patients/{patient_id}/exam-documents`: cuerpo binario, con `X-Exam-Origin` y `X-Origin-Center` en headers. La carga del paciente no cambia.
   - **Operador con `internal` recibe 403 `ORIGIN_NOT_ALLOWED`**, antes de validar el modelo y auditado.
   - El operador puede cargar para cualquier paciente del tenant; el clínico solo con vínculo (404 si no).
   - (`d510d2e`)
8. **`validate_document()`** solo aceptaba PDF, PNG y JPEG. **Sí se cambió:**
   - Rama nueva de `video/mp4` con validación estructural mínima: cajas ISO BMFF acotadas, `ftyp` con marca MP4 (no QuickTime) y `moov` presente. No decodifica el video.
   - El `else` de imagen pasó a `elif`, y un `else` final rechaza tipos sin validación propia.
   - Las ramas PDF e imagen no cambiaron.
   - **Efecto lateral probado:** la carga del paciente también acepta mp4, y `range-review` responde `unsupported`.
   - (`2be6603`)

El contrato se actualizó a lo implementado (`522f63c`), con 4 decisiones de Vicente:
- `first_name`/`last_name` en vez de `full_name`.
- Códigos de error en el estilo vigente en MAYÚSCULAS.
- Transporte de la carga por headers en una ruta por paciente.
- Validación mínima de mp4.

**Probado:** suite completa **98 OK** (`test_domain` 22, `test_mvp` 37, `test_ranges` 3 y `test_patients_contract` 36 nuevas), más 15 subpruebas, contra MongoDB local real. Las 5 pruebas prioritarias de la sección 6 del contrato están cubiertas:

| # | Prueba prioritaria | Resultado |
|---|---|---|
| 1 | Acceso cruzado entre tenants | 404, no 403, en lectura y en creación de examen |
| 2 | Paciente sin vínculo | Mismo 404 que uno inexistente |
| 3 | Operador creando examen `internal` | 403 explícito |
| 4 | Flujo admin → paciente → vínculo → clínico | El clínico lo ve en la ruta nueva y en `GET /api/patients` |
| 5 | Mismo `patient_id` o vínculo lógico en dos tenants | Sin choque |

**No probado / pendiente:**
- **El frontend no tiene pantallas para admin ni operador.** `mvp/static/app.js` asume paciente o clínico, y el login demo por botones solo ofrece esos dos roles. Son de Aron.
- **`DELETE /api/v1/care-team-links/{id}`** no se implementó: el contrato lo deja abierto (sección 7).
- **Cuenta de usuario del paciente:** el alta crea el registro de paciente, no su cuenta para iniciar sesión. `user:manage` no tiene endpoint.
- **Anonimización de `document_id` (RUT):** la ficha la devuelve a admin, operador y clínico con vínculo. Sigue abierta (sección 7, ST-004).
- **Video:** el límite de 4 MB alcanza para pocos segundos, se guarda en el documento Mongo (máximo 16 MB por documento) y no se previsualiza en la UI.
- **Ratificación:** el contrato sigue pendiente de ratificar por Sebastián y Aron.

| Fecha | Herramienta | Aporte | Evidencia | Validado por | Estado |
|---|---|---|---|---|---|
| 2026-11-30 | Claude (vía Vicente) | Implementación del contrato de pacientes, asignación y exámenes (8 puntos) con 36 pruebas nuevas; reparación del worktree | `feature/patients-care-team-contract-2026-11-30` (`c6d2d6e`..`522f63c`), `wellq-base/tests/test_patients_contract.py` | Pendiente integrante humano (Sebastián/Aron) | Implementado, pendiente de revisión |

## 7 de diciembre de 2026 — radiografías y revisión dentro de la misma clínica (frente Vicente, rumbo a la defensa del 12-12)

Misma rama `feature/patients-care-team-contract-2026-11-30`. Foco: que el flujo de exámenes quede completo y demostrable para la defensa de Duoc.

**1. Radiografías (requisito explícito del profesor). Sí hizo falta código.**
- **Antes:** `exam_documents` solo guardaba `file_kind` (`pdf`/`image`/`video`), así que una radiografía era indistinguible de cualquier PNG. El `document_type` (`blood_panel`/`urine_panel`) existía solo en el formulario estructurado heredado (`CreateExam`), que está desactivado en la app de evaluación.
- **Cambio:** `CreateExamDocumentV2.document_type: Literal['xray_image', 'clinical_document']`, con `clinical_document` por defecto, así que las cargas existentes no cambian. `xray_image` exige PNG o JPEG. Llega por el header opcional `X-Document-Type` en `POST /api/v1/patients/{id}/exam-documents`, se guarda en el documento y la respuesta lo expone.
- `validate_document()` **no se tocó**: PNG y JPEG ya se validaban.
- **Pruebas** (`d2ff9c0`):
  - Una radiografía PNG y una JPEG sintéticas se guardan como `xray_image`, con su origen y centro.
  - `range-review` responde `unsupported`, sin medidas ni diagnóstico, y no cambia el estado ni la revisión.
  - El clínico la lista, la descarga con bytes idénticos y la confirma y valida con el flujo existente; el paciente la ve en su bandeja.
  - Se rechaza `xray_image` con PDF o video, y un tipo desconocido.

**2. Revisión y asignación dentro de la misma clínica. Sin cambios de código: el aislamiento por `client_id` ya lo cubría.** Se agregaron dos pruebas con la intención en el nombre (`b2a615d`):
- **`test_admin_no_puede_vincular_paciente_y_clinico_de_clinicas_distintas`:** un clínico o paciente de otra clínica da 404 en ambos sentidos, y no se crea ningún vínculo.
- **`test_clinico_nunca_ve_examenes_de_pacientes_de_otra_clinica`:** se inserta en la base de datos un vínculo erróneo hacia un `patient_id` válido de la otra clínica. Aun así, el clínico no ve ese examen al listar, descargar, leer rangos, revisar, abrir la ficha ni cargar, y el documento ajeno queda intacto.

**Probado:** suite completa **104 OK** (`test_domain` 22, `test_mvp` 37, `test_ranges` 3 y `test_patients_contract` 42), más 15 subpruebas, contra MongoDB local real.

**Matiz para la defensa:** el aislamiento es por `client_id` (tenant). En los datos demo cada tenant tiene una sola clínica (`clinic_alpha`, `clinic_beta`), así que "misma clínica" equivale a "mismo tenant". Si un tenant tuviera varias clínicas, el modelo no lo impide: `patients` no tiene `clinic_id` y el vínculo solo valida que el clínico pertenezca al tenant.

**Bloqueos para una demo en vivo totalmente desde la interfaz (`mvp/static/app.js`):**
- **Sin pantallas para admin ni operador.** El login de la UI solo tiene los botones "paciente" y "profesional" (`/api/demo/session` acepta solo esos dos roles), y no hay formulario de clave. El alta de pacientes, la asignación y la carga con origen solo se pueden mostrar por API (curl o Postman; Swagger está desactivado con `docs_url=None`).
- **Sin carga de examen para el profesional en la UI.** Solo el paciente sube archivos, y por su ruta, que no marca `xray_image`. Una radiografía subida desde la UI queda sin `document_type`.
- **El visor sí muestra imágenes:** la lectura del clínico muestra la imagen. Pero el texto de `unsupported` dice "Las imágenes requieren transcripción u OCR", lo que es engañoso para una radiografía. Tampoco se muestra el tipo de examen.
- **Sin cuenta de paciente:** un paciente dado de alta por el admin no tiene cuenta para iniciar sesión (no hay endpoint de `user:manage`). Solo pueden entrar los pacientes sembrados.
- **Despliegue:** esta rama no está publicada. El despliegue Vercel + Atlas de `wellq-base` del 9-10 corre lo que había en ese momento; publicar esto requiere merge y redeploy (decisión del equipo).

| Fecha | Herramienta | Aporte | Evidencia | Validado por | Estado |
|---|---|---|---|---|---|
| 2026-12-07 | Claude (vía Vicente) | Tipo de examen radiografía (`xray_image`) con pruebas de punta a punta; pruebas explícitas de aislamiento por clínica; revisión de bloqueos de la UI para la demo | `feature/patients-care-team-contract-2026-11-30` (`d2ff9c0`, `b2a615d`), `wellq-base/tests/test_patients_contract.py` | Pendiente integrante humano (Sebastián/Aron) | Implementado, pendiente de revisión |

## 7 de diciembre de 2026 (tarde) — interfaz mínima para la demo del 12-12 (frente Vicente)

**Decisión del equipo:** construir nosotros lo mínimo de interfaz para mostrar la demo completa en vivo, sin curl ni Postman y sin esperar al integrante de frontend. Es un **stopgap funcional**, no reemplaza el trabajo visual de Aron; la propia interfaz lo dice ("Interfaz mínima provisoria para la demostración"). Misma rama `feature/patients-care-team-contract-2026-11-30`.

**Patrón respetado:**
- `mvp/static` es JS plano, sin framework.
- Todo lo nuevo va en `mvp/static/staff.js`, que reutiliza los helpers de `app.js`; `app.js` solo recibe ganchos mínimos.
- Textos solo vía `copy`/`t()` en es y en. Colores solo con las variables de tema, así que claro y oscuro funcionan.

**Hecho (un commit por punto, suite completa después de cada uno):**
1. **Entrada demo para admin y operador** (`34d96f0`): `/api/demo/session` acepta los 4 roles, con las personas sintéticas Alpha fijas.
   - En `test_mvp` el 422 para `admin` pasó a probarse con un rol inventado (`root`), por este cambio de decisión.
2. **Pantalla de admin** (`d6201ba`):
   - Registrar, buscar, asignar desde la fila del paciente y listar vínculos.
   - Endpoint nuevo `GET /api/v1/clinicians`; sin él no había cómo elegir profesional.
   - Errores 403, 404 y 409 traducidos por código.
3. **Pantalla de operador** (`b427f85`): búsqueda y carga de examen externo con centro obligatorio. **La UI no ofrece `internal`**, y el backend igual responde 403.
4. **Carga interna del profesional** (`a65be9b`):
   - El selector muestra solo pacientes vinculados.
   - Se corrigió el atributo `pattern` inválido del formulario de admin.
5. **Visor de radiografías** (`6272704`):
   - Para `xray_image`, el diálogo dice "Revisión de radiografía" y aclara que es revisión visual sin lectura automática ni interpretación.
   - Se quitó "Las imágenes requieren transcripción u OCR".
   - Tipo y origen visibles como etiquetas en la lista, la ficha y el diálogo. El PDF no cambió.
6. **Ingreso del paciente registrado** (`b41e270`):
   - El admin emite un **código de acceso** de 80 bits, válido 24 h, que se muestra una sola vez; en la base de datos solo queda su digest.
   - El paciente entra con ese código en un campo único del login.
   - Respeta la decisión del 8-10 de no usar formulario de correo y clave.
   - Es un mecanismo de demo, no autenticación real. Está documentado en el contrato (sección 4b).

**Probado:**
- **Suite completa: 111 OK** (`test_domain` 22, `test_mvp` 37, `test_ranges` 3 y `test_patients_contract` 49), más 15 subpruebas, contra MongoDB local real.
- **Navegador**, con la app corriendo en local:
  - Flujo de punta a punta: admin registra a una paciente sintética → la asigna → el operador sube su radiografía PNG desde un centro externo → el clínico la ve y la abre con el visor de radiografía → sube un PDF interno → el admin emite el código → la paciente entra con el código y ve su radiografía.
  - El 409 por duplicado y el código inválido se muestran con mensajes legibles.
  - Inglés y tema claro sin textos sin traducir; ancho de celular sin scroll horizontal.
  - La vista del paciente sembrado sigue igual.

**No probado / límites conocidos:**
- No se probó en un celular físico ni en Safari, solo en el navegador integrado: Chromium y emulación de celular.
- Los archivos para la prueba en navegador se generaron en la propia página (PNG con canvas, PDF de ejemplo de la app), no con el diálogo nativo de archivos.
- El operador no ve lo que cargó en sesiones anteriores: no tiene `exam:read` por contrato, así que la lista de "cargas recientes" es solo de la sesión.
- **El profesional no puede asignarse pacientes ni ver pacientes sin vínculo**, por diseño. El admin debe asignar antes de la demo, o en vivo.
- **No está desplegado.** El despliegue Vercel + Atlas de `wellq-base` (9-10) no tiene esta rama; publicarla requiere merge y redeploy (decisión del equipo).

| Fecha | Herramienta | Aporte | Evidencia | Validado por | Estado |
|---|---|---|---|---|---|
| 2026-12-07 | Claude (vía Vicente) | Interfaz mínima (stopgap) para la demo: entrada de admin/operador, pantallas de admin y operador, carga interna del profesional, visor de radiografías, código de acceso del paciente; endpoints `GET /api/v1/clinicians` y de código de acceso con pruebas | `feature/patients-care-team-contract-2026-11-30` (`34d96f0`..`b41e270`), `wellq-base/mvp/static/staff.js`, `tests/test_patients_contract.py` | Pendiente integrante humano (Sebastián/Aron) | Implementado, probado en navegador local; pendiente revisión y despliegue |
| 2026-12-02 | Claude (vía Vicente) | Informe consolidado del frente Vicente (estado, integración, cumplimiento, UX, seguridad y plan al 9-12), solo análisis. Se corrige un reporte anterior: el aviso tras "Cambiar perfil" era un falso positivo | `Fase 2/Evidencias Proyecto/Evidencias de documentación/INFORME_CONSOLIDADO_VICENTE_2026-12-02.md` y capturas | Pendiente integrante humano (Sebastián/Aron) | Para revisión del equipo |


## 1 de diciembre de 2026 — despliegue de la rama del contrato en Vercel, proyecto aparte (frente Vicente)

Objetivo: tener la rama `feature/patients-care-team-contract-2026-11-30` en una URL pública para probarla y mostrarla el 12-12, **sin tocar** la publicación de octubre (`wellq-mvp.vercel.app`).

**Por qué un proyecto aparte.** `wellq-mvp` vive en el equipo Vercel `capstone-2a4b`, que es de Sebastián, y la sesión Vercel de Vicente no tiene acceso: la API devuelve 404. El cluster Atlas `wellq-demo` también es de Sebastián. Se decidió, con autorización de Vicente, crear un proyecto nuevo en la cuenta de Vicente.

| Qué | Valor |
|---|---|
| URL pública | https://wellq-mvp-preview.vercel.app |
| Proyecto Vercel | `wellq-mvp-preview` (cuenta `vicentelopezhandres-7712`, Hobby, preset FastAPI, Python 3.12) |
| Base de datos | `wellq_demo_preview`, nueva y vacía al inicio, en el cluster Atlas de Vicente (`atlas-fulvous-helmet`). No toca los datos de octubre ni los de la app Node |
| Código desplegado | `8d34bb6`, exportado con `git archive`: solo archivos commiteados |
| Variables (solo nombres) | `WELLQ_MONGO_URI` (la cargó Vicente), `WELLQ_JWT_SECRET` y `WELLQ_DEMO_PASSWORD` (aleatorias, nunca mostradas), `WELLQ_DATABASE`, `WELLQ_ALLOWED_HOSTS`, `WELLQ_DEMO_ROLE_ACCESS`. Todas en Production y marcadas sensitive |

**Fallo real encontrado en Vercel, que no aparecía en local.**
- **Síntoma:** el primer arranque contra la base vacía dio 500 `FUNCTION_INVOCATION_FAILED`.
- **Causa:** el log mostró `pymongo.errors.CollectionInvalid: collection clinicians already exists`. Dos instancias arrancaron a la vez (pedidos a `/` y `/favicon.ico`) y ambas intentaron crear las colecciones.
- **Arreglo** (commit `8d34bb6`): se ignora esa carrera, tanto `CollectionInvalid` como `OperationFailure` 48 `NamespaceExists`, este último encontrado por el propio test.
- **Test:** `test_initialize_tolerates_concurrent_cold_starts` falla sin el arreglo y pasa 5 de 5 veces con él.
- **Suite:** 112/112 con 15 subtests.

**Flujo completo verificado contra la URL pública** (Chromium del panel, datos ficticios):
1. Admin registra a `pac_valentina_vercel` y lo asigna a Demo Clinician Alpha.
2. El operador sube una radiografía PNG con centro "Clínica Externa Ñuñoa" (201, las tildes llegan bien).
3. El profesional la ve con tipo y origen y la abre en el visor de radiografía; la imagen llega íntegra desde Atlas.
4. El profesional sube un PDF interno, que se renderiza con PDF.js.
5. Admin genera un código de acceso.
6. Un código inválido muestra el mensaje legible.
7. La paciente entra con su código y ve los dos exámenes.

**Diferencias medidas entre Vercel y local:**
- **Tamaño de archivo:**

  | Tamaño | Resultado |
  |---|---|
  | 3,98 MB | 201 |
  | 4,24 MB | 413 `FILE_TOO_LARGE` (JSON de la app; en local es igual) |
  | 4,96 MB | 413 `FUNCTION_PAYLOAD_TOO_LARGE` en **texto plano de Vercel**, sin llegar a la app |

  La UI corta en 4 MiB antes de enviar, así que el usuario no ve ese caso; un cliente API sí.
- **MP4:** un mp4 mínimo da 201.
- **Arranque en frío:** el primer `/api/health` tras desplegar tardó 3,9 s; en caliente, 0,35–0,5 s. La URL de octubre tardó 10,4 s en frío.
- **URL por despliegue:** `*-vicentelopezhandres-7712.vercel.app` pide login de Vercel (302); la pública no.

**Datos de prueba que quedaron en `wellq_demo_preview`:**
- `pac_valentina_vercel` con 2 exámenes.
- 4 archivos de ruido (PNG de 3,6–4,0 MB) y un mp4 mínimo en `patient_alpha_unlinked`, que ningún profesional ve.

No se borró nada. Antes de presentar conviene decidir si se limpia la base.

**Actualización 1-12 (noche): base limpiada.** Vicente borró la base `wellq_demo_preview` en Atlas; se comprobó desde la API pública que ya no existía (login demo → 403 `DEMO_PROFILE_UNAVAILABLE`). Se redesplegó el mismo commit `8d34bb6` para resembrar. Verificado: los cuatro roles entran; admin ve solo `patient_alpha` y `patient_alpha_unlinked`, con un único vínculo (`patient_alpha` → `clinician_alpha`); el profesional y la paciente tienen 0 documentos.

No se hizo merge a `main` ni a `develop`, y `wellq-mvp` (octubre) no se tocó; su `/api/health` sigue respondiendo 200.

**Corrección de fechas:** las dos entradas anteriores fechadas "7 de diciembre" corresponden en realidad a trabajo anterior a hoy (1-12, según los logs de Vercel); se dejan tal cual para no reescribir historia.

| Fecha | IA | Aporte | Evidencia | Validación | Estado |
|---|---|---|---|---|---|
| 2026-12-01 | Claude (vía Vicente) | Despliegue de la rama en proyecto Vercel aparte con BD separada; arreglo de carrera en arranques en frío concurrentes con test; recorrido completo y pruebas de límites contra la URL pública | https://wellq-mvp-preview.vercel.app, commit `8d34bb6`, `wellq-base/DEPLOYMENT.md` | Pendiente integrante humano (Sebastián/Aron) | Desplegado y probado; pendiente decisión sobre URL de la defensa |
| 2026-12-02 | Codex | Revisión de los cuatro perfiles en Brave y mejoras de carga, asignación y grilla de administración y operador. Se limpia el borrador al cambiar de paciente y el selector de archivos se adapta al tipo de examen. | `mvp/static/staff.js`, `mvp/static/style.css`. Suite local con MongoDB: 112 pruebas y 15 subcasos. Recorrido local con interfaz, API y datos ficticios: alta, búsqueda, asignación, carga externa e interna y acceso del paciente a ambos archivos. | Pendiente integrante humano | Listo para revisión. Pendiente desplegar la rama y verificar la presentación en la URL pública. |

## 2026-12-08 — Integración del PR #11 en la rama del contrato de pacientes

Contexto: el equipo decidió usar `main` como base técnica para la defensa del 12-12, y esta rama (PR #12) es la candidata principal a integrarse ahí, en lugar de `develop`.

| Campo | Detalle |
|---|---|
| Rama | `feature/patients-care-team-contract-2026-11-30` |
| Hash exacto del commit final | `ec46c5d` es el último commit con código: el merge del PR #11, que es lo que se probó y lo que está desplegado. Encima solo va el commit de este registro, que no toca código. El hash definitivo de la punta de la rama se ve con `git rev-parse origin/feature/patients-care-team-contract-2026-11-30`. |
| Resultado de CI | **Synthetic domain checks: pasa. MongoDB MVP checks: falla.** La falla es del runner de GitHub Actions, no del código: `mongo:8.0.26` no arranca en kernels Linux 6.19 o más nuevos (log del run `47575770948`: "MongoDB cannot start: Linux kernel versions 6.19 and newer has a known incompatibility", SERVER-121912). La misma suite, contra un MongoDB local, da 112 pruebas aprobadas y 15 subcasos. **El fix de Sebastián `a915b88` sigue pendiente de confirmar:** al 08-12 ese hash no existe en GitHub (la API responde 422 "No commit found") ni en ninguna rama remota descargada. |
| Quién revisó | Sebastián González, vía PR #11 (`fix/preparacion-demo-wellq-2026-12-02`, commit `f69e636`, ya fusionado en esta rama). Además, la auditoría técnica externa del 8-12, según informó Vicente; no hay un registro de esa auditoría en este repositorio. |
| Recorrido probado | Contra https://wellq-mvp-preview.vercel.app, redesplegada con `ec46c5d`; el `staff.js` servido tiene el mismo SHA-256 que el del repo. Datos ficticios. (1) El admin registra a `demo_defensa_0812` y lo asigna a Demo Clinician Alpha. (2) El operador sube una radiografía PNG externa con "Centro Ficticio Sur". (3) El profesional la ve con su tipo, origen y centro, y sube un examen interno. (4) El admin genera un código de acceso. (5) El paciente entra con ese código y ve los dos exámenes. **Fix del PR #11, verificado en la interfaz:** con un borrador a medias para `patient_alpha` (centro y archivo cargados), al elegir "Cargar examen" en otro paciente el centro y el archivo quedan vacíos. Además, sin paciente elegido los controles de carga quedan deshabilitados; al elegir radiografía, el selector solo acepta PNG y JPG; "Asignar" queda deshabilitado hasta elegir profesional; y si no quedan profesionales disponibles, el selector lo dice. |
| Defectos conocidos | **1. Un examen subido antes de asignar al paciente con un profesional nunca le aparece a ese profesional.** Al subir el examen se guarda la lista de profesionales vinculados en ese momento (`mvp/app.py:566`), y la vista del profesional filtra por esa lista guardada (`mvp/app.py:224`); el vínculo creado después no la actualiza. **2. Error 503 al generar un código de acceso cuando dos identificadores de paciente difieren solo en mayúsculas/minúsculas** (por ejemplo, `Caso_A` y `caso_a`). El correo interno del paciente se deriva del identificador en minúsculas (`mvp/app.py:469`) y choca con el índice único. Ninguno de los dos está corregido en esta rama. |

Lo que no se hizo: no se tocaron `main` ni `develop`, y el PR #12 no se cerró ni se fusionó. El merge del PR #11 no borró `INFORME_CONSOLIDADO_VICENTE_2026-12-02.md` ni sus capturas: el PR #11 sale de `886bc33`, anterior a ese informe, así que no lo contiene, pero tampoco lo elimina. En `wellq_demo_preview` quedaron los datos ficticios de este recorrido: `demo_defensa_0812`, con 2 exámenes y un código de acceso vigente hasta el 09-12.

| Fecha | IA | Aporte | Evidencia | Validación | Estado |
|---|---|---|---|---|---|
| 2026-12-08 | Claude (vía Vicente) | Merge del PR #11 en la rama del contrato, suite completa, redespliegue en `wellq-mvp-preview` y recorrido completo en vivo, con verificación del fix de borradores | Merge `ec46c5d`; 112 pruebas aprobadas y 15 subcasos; despliegue `dpl_5sewo4BhxRNafWzVvB1SdbHwSvoW` | Pendiente integrante humano | Probado; pendiente cambiar la base del PR #12 a `main` (lo hace Vicente) |

### Actualización del 8 de diciembre — CI de MongoDB

El parche `a915b88` pasó [MongoDB MVP checks](https://github.com/seebago/capstone/actions/runs/48201376249/job/147954270843) en Ubuntu 22.04 con MongoDB 8.0.26, 62 pruebas aprobadas y 15 subcasos. El [PR #13](https://github.com/seebago/capstone/pull/13) lleva ese ajuste a revisión para `main`. El PR #12 recibe el mismo cambio de workflow para verificar su propia suite en GitHub.

| Fecha | IA | Aporte | Evidencia | Validación | Estado |
|---|---|---|---|---|---|
| 2026-12-08 | Codex (vía Sebastián) | Aplicar al PR #12 el runner de integración verificado en la rama del parche | `.github/workflows/mvp.yml`, PR #12 y PR #13 | Pendiente integrante humano | En validación en Actions |
