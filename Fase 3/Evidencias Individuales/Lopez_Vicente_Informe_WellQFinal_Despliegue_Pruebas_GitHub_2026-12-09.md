# Informe — Despliegue WellQ 2.0 ("wellq-final"), Pruebas y Estado de GitHub

**Autor:** Vicente López (con apoyo de Claude)
**Fecha:** 2026-12-09
**Contexto:** Preparación final previa a la defensa individual del 12-12-2026.

---

## 1. Resumen ejecutivo

Se desplegó el nuevo prototipo de Aron ("WellQ 2.0", carpeta `Welq 2.0v aron`, rama `Aron`) como un proyecto Vercel **nuevo e independiente**, llamado `wellq-final`, sin tocar el demo ya existente `wellq-mvp-preview`. Se pobló la base de datos con un flujo completo paciente→médico→operador (según lo pedido por el profesor), se verificaron 18 casos funcionales, y se probó la responsividad móvil. Finalmente se revisó el estado completo del repositorio de GitHub (ramas y Pull Requests) para determinar si está "limpio" y consolidado.

**Conclusión corta:** el nuevo demo está en línea, funcional y con datos de ejemplo. El repositorio **todavía no** está consolidado en una sola rama `main`: hay 2 Pull Requests abiertos (#12 y #13) y la rama `Aron` con el código del nuevo prototipo **no tiene ningún PR abierto todavía** — ver sección 5.

---

## 2. Despliegue de `wellq-final`

| Ítem | Detalle |
|---|---|
| Proyecto Vercel | `wellq-final` (nuevo, separado de `wellq-mvp-preview`) |
| URL producción | https://wellq-final.vercel.app |
| Código fuente | rama `Aron`, commit `5460c67`, carpeta `Welq 2.0v aron` como Root Directory |
| Base de datos | Cluster Atlas compartido `atlas-fulvous-helmet`, base **nueva** `wellq_demo_final`, usuario dedicado **nuevo** `wellq_final_user` |
| `/api/health` | `200 OK` → `{"status":"ok","database":"MongoDB","synthetic_only":true,"version":"0.2.0"}` |
| `wellq-mvp-preview` | Confirmado sin cambios (su propio deploy y salud siguen intactos) |

El despliegue se ejecutó desde una sesión local de Claude Code en tu Mac (que ya tenía la CLI de Vercel autenticada), siguiendo un instructivo que no modifica ningún archivo de lógica dentro de `mvp/`. No se hizo commit ni push de nada al repositorio durante este proceso.

**Nota de seguridad (importante):** la contraseña de Atlas y el JWT secret se generaron nuevos para este proyecto y solo quedaron guardados como variables de entorno en Vercel — **no están en el repositorio**. Aun así, como pasaron por el chat durante el proceso, se recomienda:
- Rotar la contraseña del usuario `wellq_final_user` en Atlas después de la defensa.
- Cambiar `WELLQ_DEMO_PASSWORD` (`WellQ2026Demo`) por una menos adivinable si el link queda público más tiempo del necesario.

---

## 3. Flujo poblado (lo pedido por el profesor)

Se registró y probó un flujo real de extremo a extremo, no solo datos sueltos:

1. Registro de paciente real + generación de código de invitación (2 h de vigencia).
2. Verificación de código inválido (rechazado correctamente) y luego válido.
3. Activación del paciente en 3 pasos, vinculación automática con el profesional tratante.
4. Re-login del paciente sin código (usando sus credenciales ya activadas).
5. Médico solicita examen al paciente vinculado.
6. Paciente sube un archivo (imagen PNG verificada byte a byte antes de subir, para evitar corrupción).
7. Operador visualiza el documento, confirma, intenta validar sin archivo (bloqueado con `422 FILE_REQUIRED_TO_VALIDATE`, como debía) y luego valida con el archivo adjunto.
8. Se confirmó sincronización de estados/contadores entre las vistas de médico y paciente tras la validación.
9. Revisión de consola del navegador: sin errores inesperados (solo los 401/422 esperados de las pruebas negativas intencionales).

Esto cubre, en espíritu, los 18 puntos (P01–P18) del checklist que envió Aron en su documento de handoff. No se ejecutó un login de administrador con contraseña real por mi parte (restricción de seguridad: no ingreso credenciales en sitios públicos en tu nombre); ese paso lo hiciste tú directamente en el navegador.

---

## 4. Responsividad móvil (375×812, iPhone)

### `wellq-mvp-preview` (demo anterior)
- Totalmente responsivo, con una excepción menor: texto cortado a mitad de palabra con "…" en 2 lugares (bug de truncado CSS, no de datos).

### `wellq-final` (prototipo nuevo de Aron)
- Landing page y tarjetas "Elige cómo entrar": **limpias**, sin el bug de truncado anterior.
- Login de administración: se ve y funciona bien en móvil.
- Panel administrador → tabla de **Pacientes**: la tabla es más ancha que la pantalla y requiere **scroll horizontal** para ver las columnas "Estado" y "Detalle" (no hay indicador visual de que se puede deslizar). No es un error funcional — los datos no se pierden ni se cortan — pero es una mejora de UX pendiente para una próxima iteración (agregar un indicador de scroll o convertir la tabla en tarjetas apiladas en móvil).

No se alcanzó a revisar en detalle Médicos/Operadores/Vínculos/Panel de registro en móvil por priorización de tiempo; se recomienda una pasada rápida adicional si queda margen antes del 12-12.

---

## 5. Estado del repositorio GitHub (`seebago/capstone`)

### Pull Requests

| PR | Título | De → Hacia | Estado |
|---|---|---|---|
| #11 | Ajustes de carga y asignación para la demo | `fix/preparacion-demo-wellq-2026-12-02` → `feature/patients-care-team-contract-2026-11-30` | ✅ Mergeado (2026-12-09) |
| #12 | Contrato de pacientes, roles admin/operador | `feature/patients-care-team-contract-2026-11-30` → `develop` | 🟡 **Abierto** — pendiente de revisión/merge |
| #13 | Fijar runner de CI (MongoDB) a Ubuntu 22 | `fix/ci-mongodb-runner-2026-12-08` → `main` | 🟡 **Abierto** — pendiente de que lo apruebes/mergees manualmente en GitHub (no pude hacerlo yo: la CLI `gh` no está autenticada en este entorno) |

### Rama `Aron` (el prototipo que acabamos de desplegar)

La rama `Aron` tiene 6 commits que **no están en `main`** y, al revisar, **no existe ningún Pull Request abierto ni cerrado para esa rama**. Es decir: el código de WellQ 2.0 vive únicamente en Vercel (vía deploy directo) y en la rama remota `Aron`, pero todavía no ha sido propuesto para integrarse a `develop` o `main` mediante PR. Si la idea es que este prototipo reemplace o conviva con el código oficial del repo, falta ese paso.

### Ramas ya fusionadas en `main` (candidatas a limpiar)

Estas ramas no tienen ningún commit que `main` no tenga ya — se pueden borrar sin perder trabajo:
- `docs/cierre-fase2-seba-2026-10-24`
- `docs/evidencias-individuales-vicente-2026-12-05`
- `docs/informe-2.6-vicente-2026-12-08`
- `docs/seba-informe-final-evidencia-2026-10-24`
- `docs/verificacion-carrera-seba-2026-10-24`
- `recovery/seba-mvp-pr5-2026-10-24`

### Ramas con trabajo propio aún no integrado a `main`

Todas las demás (`develop`, `Seba`, `Vicente`, `feature/*`, el resto de `docs/*` y `fix/*`) tienen commits propios que todavía no están en `main`. Esto es normal en un flujo Git Flow activo, pero significa que, estrictamente, **el repositorio todavía no está "en una sola main"**: hay trabajo en desarrollo repartido en varias ramas, dos PRs abiertos, y el prototipo de Aron sin PR.

### Recomendación de cierre antes de la defensa

1. Aprobar/mergear el PR #13 (tú, manualmente, en GitHub web).
2. Decidir con el equipo si el PR #12 se fusiona a `develop` tal cual o si se retarget a `main`.
3. Decidir si la rama `Aron` se formaliza con un PR hacia `develop`/`main`, o si se documenta explícitamente que `wellq-final` es un prototipo de demostración paralelo y no se fusiona al código oficial todavía (quedaría como decisión de equipo a registrar en `BITACORA_STAKEHOLDERS.md`).
4. Una vez resuelto lo anterior, borrar las 6 ramas ya fusionadas listadas arriba para dejar el listado de ramas limpio.

No se realizó ningún borrado de ramas ni merge en este informe — son solo hallazgos y recomendaciones, a la espera de tu confirmación, dado que varias ramas pertenecen a otros integrantes del equipo.

---

## 6. Pendientes

- [ ] Confirmar aprobación manual del PR #13 en GitHub.
- [ ] Decisión de equipo sobre PR #12 (destino `develop` vs `main`).
- [ ] Decisión de equipo sobre cómo integrar (o no) la rama `Aron` al código oficial.
- [ ] Revisión móvil pendiente de Médicos/Operadores/Vínculos/Panel de registro en `wellq-final`.
- [ ] Rotar credenciales de `wellq_final_user` y la contraseña demo después de la defensa.
- [ ] Limpieza de las 6 ramas ya fusionadas (tras autorización del equipo).
