# Bitácora de Handoff, Protección de Código, Despliegue en Vercel y Plan de Pruebas — WellQ 2.0 (Rama `Aron`)

> **Dirigido a:** compañeros de equipo y cualquier agente de IA (Codex, Antigravity, Copilot, Claude, etc.) que revise, pruebe o despliegue la carpeta **`Welq 2.0v aron`** en **Vercel + MongoDB Atlas**.
> **Estado verificado:** **118/118 pruebas automatizadas aprobadas (`118 passed, 15 subtests passed, 0 failed`)** y `node --check` sin errores.

---

## 1. REGLAS ESTRICTAS PARA COMPAÑEROS E IAs — QUÉ NO SE DEBE TOCAR

> [!CAUTION]
> **INSTRUCCIÓN PARA AGENTES DE IA Y DESARROLLADORES:** Antes de modificar cualquier archivo dentro de `Welq 2.0v aron/`, leer esta sección completa. Todo lo listado abajo está probado con `pytest` (118 pruebas en verde). **NO refactorizar, NO revertir y NO simplificar estos componentes.**

### Archivos y reglas INTACTO / NO TOCAR
1. **`mvp/security.py` — NO mezclar `PERMISSIONS` con `ORDER_PERMISSIONS`:**
   - `PERMISSIONS` cumple exactamente el contrato de equipo validado por `test_permissions_match_contract`.
   - Los permisos de órdenes de exámenes viven separados en `ORDER_PERMISSIONS`. **No moverlos dentro de `PERMISSIONS`.**
2. **`mvp/database.py` — NO eliminar ninguna de las 13 colecciones ni sus índices:**
   - Colecciones obligatorias: `tenants`, `patients`, `clinics`, `clinicians`, `cases`, `users`, `care_team_links`, `clinical_tests`, `security_events`, `exam_documents`, **`logins`**, **`invitation_codes`**, **`exam_orders`**.
   - `initialize(db, password)` tolera arranques en frío concurrentes en Vercel (serverless). **No quitar los `try/except CollectionInvalid / OperationFailure(code=48)`.**
   - Mantener `normalize_phone()` para normalizar teléfonos en `logins` e `invitation_codes`.
3. **`mvp/app.py` — NO modificar ni eliminar estas reglas de negocio:**
   - **Aislamiento multi-tenant:** `client_id` SIEMPRE proviene del token JWT (`ctx.client_id`), nunca del body ni query params.
   - **CSP en middleware `headers()`:** mantener `img-src 'self' blob:`, `worker-src 'self'`, `object-src 'none'`, `frame-ancestors 'none'` (validado por `test_local_pdf_viewer_assets_and_policy`).
   - **Login separado JWT (`/api/auth/patient/check-phone`, `/api/auth/patient/verify-invitation`, `/api/auth/patient/login`, `/api/auth/staff/login`):** no volver al login directo sin clave en UI; mantener respuesta `403 ACCOUNT_BLOCKED` para cuentas bloqueadas.
   - **Códigos de invitación de 2 horas (`INVITATION_CODE_HOURS = 2`):** no quitar validación de expiración (`INVITATION_CODE_EXPIRED`) ni el marcado `status: 'used'` / `superseded`.
   - **Eliminación lógica (*soft-delete*):** `DELETE /api/v1/patients/{id}`, `/clinicians/{id}` y `/operators/{id}` SIEMPRE marcan `state: 'deleted'`; **nunca usar `delete_one`**.
   - **Órdenes de exámenes (`/api/v1/exam-orders*`):** no permitir pasar a `validated` sin `document_id` (`422 FILE_REQUIRED_TO_VALIDATE`). No alterar las rutas originales de `exam_documents` para `operator` (el contrato exige que `operator` reciba `403` en `GET /api/v1/exam-documents` y al marcar `internal` en `/api/v1/patients/{id}/exam-documents`).
   - **Auditoría:** mantener los registros en `security_events` para cada operación crítica.
4. **`mvp/static/index.html`, `app.js` y `staff.js` — NO quitar estos IDs ni flujos:**
   - Mantener los IDs `enter-patient`, `enter-clinician`, `enter-admin`, `enter-operator` en los 4 botones del selector de perfil (son verificados por `test_health_and_ui` y `test_demo_buttons_cover_four_roles_with_fixed_alpha_personas`), pero **NO volver a conectarles `enterDemo(...)`** (deben abrir `#role-login-view` vía `[data-login-role]`).
   - Mantener los 4 modales con desenfoque: `#admin-register-dialog`, `#clinician-upload-dialog`, `#clinician-order-dialog`, `#order-upload-dialog` y `#order-preview-dialog`.
   - Mantener los placeholders genéricos (`ejemplo@gmail.com` y `+56 9 1234 5678`) sin exponer credenciales reales en la pantalla inicial.
   - Mantener el menú `👤 Perfil` con Nombre, Edad, Correo, Teléfono y `Cerrar sesión`.
   - Mantener `scopedExamItems()` en `app.js` (unifica `exam_documents` + `exam_orders` en los contadores por paciente).
5. **No subir nunca a Git ni a Vercel:** `.runtime/`, `__pycache__/`, `.pytest_cache/`, `.env`, claves privadas ni datos de pacientes reales.

### Qué SÍ se puede tocar al desplegar en Vercel
- Variables de entorno en el panel de **Vercel Project Settings**.
- Si Vercel requiere ajustar `vercel.json` (solo configuración de despliegue, nunca lógica de `mvp/`).
- Si se despliega desde una subcarpeta distinta, configurar **Root Directory = `Welq 2.0v aron`** en Vercel.

---

## 2. Guía exacta para desplegar en Vercel + MongoDB Atlas

### Configuración en Vercel
1. **Root Directory:** `Welq 2.0v aron`
2. **Entrypoint:** `app.py` (ya configurado en `vercel.json` con `maxDuration: 60`).
3. **Dependencias:** `requirements.txt` / `requirements.lock.txt`.

### Variables de entorno obligatorias en Vercel
| Variable | Valor requerido | Regla estricta (`mvp/settings.py`) |
| :--- | :--- | :--- |
| `WELLQ_MONGO_URI` | `mongodb+srv://<usuario>:<clave>@<cluster>.mongodb.net/?retryWrites=true&w=majority` | Acceso de red habilitado en Atlas (`0.0.0.0/0` para serverless Vercel). |
| `WELLQ_DATABASE` | `wellq_demo_preview` (o `wellq_demo`) | **DEBE comenzar con `wellq_demo`** (si no, lanza `RuntimeError`). |
| `WELLQ_JWT_SECRET` | Cadena aleatoria segura | **Mínimo 32 caracteres.** |
| `WELLQ_DEMO_PASSWORD` | Ej: `WellQ2026Demo` | **Mínimo 12 caracteres.** |
| `WELLQ_ALLOWED_HOSTS` | Ej: `tu-app.vercel.app` (o varios separados por coma) | **Hostnames exactos en minúsculas, SIN `https://`, SIN puerto y SIN `*`.** Si falta, la app responde `403 LOCAL_DEMO_ONLY`. |
| `WELLQ_DEMO_ROLE_ACCESS` | `false` | Dejar en `false` para exigir login JWT real. |

> [!NOTE]
> Al primer request en Vercel, `initialize(db, demo_password)` crea automáticamente las **13 colecciones**, sus índices y los usuarios demo sintéticos en la base `WELLQ_DATABASE`. **No hace falta correr scripts manuales de migración.**

### Credenciales demo iniciales (con `WELLQ_DEMO_PASSWORD=WellQ2026Demo`)
| Rol | Identificador | Contraseña |
| :--- | :--- | :--- |
| **Paciente (registrado)** | `+44 20 7946 0001` | `WellQ2026Demo` |
| **Profesional (Médico)** | `clinician.alpha@wellq.test` | `WellQ2026Demo` |
| **Administrador** | `admin.alpha@wellq.test` | `WellQ2026Demo` |
| **Operador** | `operator.alpha@wellq.test` | `WellQ2026Demo` |

---

## 3. Plan completo de pruebas de verificación (para compañero o IA)

### A. Verificación automatizada previa al despliegue (local)
Ejecutar dentro de `Welq 2.0v aron` con MongoDB corriendo en `127.0.0.1:27018`:
```powershell
node --check mvp/static/app.js
node --check mvp/static/staff.js
python -m pytest tests/ -q
```
**Resultado esperado:** `118 passed, 15 subtests passed` (`0 failed`, `0 errors`).

---

### B. Checklist de pruebas funcionales end-to-end (en Vercel o local)

| # | Módulo | Pasos exactos a ejecutar | Resultado esperado |
| :--- | :--- | :--- | :--- |
| **P01** | **Salud del sistema** | Abrir `GET /api/health` en el navegador. | Responde `200 OK` con `{"status":"ok","database":"MongoDB",...}`. |
| **P02** | **Selector de perfiles y placeholders** | Abrir `/` (pantalla inicial). Revisar los 4 botones y abrir Paciente y Profesional. | Muestra 4 botones separados (`Paciente`, `Profesional`, `Administración`, `Operador`). Placeholders genéricos (`+56 9 1234 5678` y `ejemplo@gmail.com`). Botón `← Volver a perfiles` funciona. |
| **P03** | **Login Administrador (JWT)** | Elegir `Administración` → ingresar `admin.alpha@wellq.test` + contraseña demo. | Entra al panel de Administrador con barra lateral de 5 opciones (`Pacientes`, `Médicos`, `Operadores`, `Vínculos`, `➕ Panel de registro`). |
| **P04** | **Registro Paciente + Código 2h** | En Admin → clic en `➕ Panel de registro` → pestaña `Paciente` → registrar nombre, apellido, correo, fecha nacimiento y **teléfono** (ej. `+56 9 5555 1111`). | Se abre modal con fondo borroso. Al guardar, muestra en pantalla el **código de invitación de 8 caracteres (`XXXX-XXXX`)** con vencimiento de **2 horas**. |
| **P05** | **Vínculo Paciente–Médico** | En Admin → `🔗 Vínculos` → seleccionar el paciente recién creado y `Demo Clinician Alpha` → `Asignar`. | Se crea el vínculo y aparece en la tabla desplegable de Vínculos. |
| **P06** | **Activación Paciente en 3 pasos (código inválido y válido)** | Cerrar sesión desde `👤 Perfil` → elegir `Paciente` → ingresar `+56 9 5555 1111` → `Verificar número`. Primero ingresar un código falso (`AAAA-0000`), luego el código real `XXXX-XXXX` → crear contraseña (ej. `MiClave2026`). | 1) Número reconocido como invitado.<br>2) Código falso rechazado (`El código de invitación es incorrecto o ya fue utilizado`).<br>3) Código válido abre el paso de crear contraseña.<br>4) Al crear contraseña inicia sesión con JWT. |
| **P07** | **Re-ingreso Paciente registrado (2 pasos)** | Cerrar sesión → elegir `Paciente` → ingresar `+56 9 5555 1111` → `Verificar número` → ingresar `MiClave2026`. | Ya **no pide código de invitación**; pide directo la contraseña y entra. Si ingresa contraseña incorrecta → error de credenciales. |
| **P08** | **Menú Perfil y Cerrar sesión** | Con sesión iniciada en cualquier rol, hacer clic en `👤 Perfil` en la barra superior. | Despliega Nombre, Edad (si tiene fecha de nacimiento), Correo, Teléfono y botón rojo `Cerrar sesión` que limpia la sesión. |
| **P09** | **Admin: Editar, Bloquear y Soft-Delete (Pacientes)** | En Admin → `👥 Pacientes` → desplegar un paciente → probar `✏️ Editar`, luego `🔒 Bloquear`, intentar iniciar sesión con ese paciente, volver y `🔓 Desbloquear`, y finalmente probar `🗑️ Eliminar` en un paciente de prueba. | 1) Edición se guarda.<br>2) Mientras está bloqueado, login devuelve *"Esta cuenta se encuentra bloqueada"*.<br>3) Al eliminar desaparece de la tabla pero **sigue en MongoDB con `state: "deleted"`**. |
| **P10** | **Admin: Registrar, Editar, Bloquear y Soft-Delete (Médico y Operador)** | En Admin → `➕ Panel de registro` → crear un Médico nuevo y un Operador nuevo (correo + clave inicial). Iniciar sesión con ambos (sin código). Luego desde `🩺 Médicos` y `📋 Operadores` probar Editar, Bloquear (verificar que bloquea login) y Eliminar lógico. | Ambos inician sesión de inmediato con correo + contraseña sin código. Bloqueo impide login (`403`). Soft-delete oculta del frontend y conserva en MongoDB. |
| **P11** | **Admin: Re-emitir código de invitación (2h)** | En Admin → `👥 Pacientes` → desplegar un paciente activo con teléfono → clic en `📨 Código invitación (2h)`. | Genera un nuevo código `XXXX-XXXX` válido por 2h e invalida (`superseded`) cualquier código pendiente anterior. |
| **P12** | **Profesional: Vista inicial y filtro de Pacientes** | Iniciar sesión como Médico (`clinician.alpha@wellq.test`). Revisar que lo primero visible sean los Exámenes. Ir a `👥 Pacientes`, buscar y seleccionar un paciente. | Lo primero que se ve son los Exámenes (sin formulario de carga estorbando arriba). Al elegir un paciente se filtra por ese paciente y se actualizan los 4 contadores (`Exámenes visibles`, `Pendientes`, `Confirmados`, `Validados`). |
| **P13** | **Profesional: Solicitar orden de examen (modal borroso)** | En Profesional → barra lateral → `📝 Solicitar examen` → elegir paciente vinculado, escribir nombre (ej. *"Hemograma completo"*), tipo e indicaciones → guardar. | Se abre modal con fondo borroso. Al guardar, aumenta en +1 el contador **`Pendientes`** del paciente y aparece en **Historial de exámenes**. |
| **P14** | **Profesional: Subir examen interno (modal borroso)** | En Profesional → barra lateral → `📤 Subir examen` → elegir paciente vinculado y subir un PDF/PNG ficticio. | Se abre modal con fondo borroso, sube el archivo y aparece en la lista de exámenes. |
| **P15** | **Paciente: Ver Estado de exámenes y subir archivo externo** | Iniciar sesión con el paciente al que se le pidió *"Hemograma completo"* → barra lateral → `📊 Estado de exámenes`. Verificar estado `Pendiente`. Hacer clic en `📤 Subir archivo (centro externo)`, escribir centro (ej. *"Lab Externo Sur"*) y subir un PDF/imagen. | La orden muestra el archivo adjunto y el centro externo. Además aparece el botón `👁️ Ver documento`. |
| **P16** | **Operador: Confirmar, bloquear validación sin archivo, ver documento y validar** | Iniciar sesión como Operador (`operator.alpha@wellq.test`) → `📋 Órdenes de exámenes`:<br>1) En una orden **sin archivo**, presionar `✓ Confirmar` y verificar que el botón de validar queda bloqueado (`🔒 Validar (sube archivo primero)`).<br>2) En la orden **con archivo**, presionar `👁️ Ver documento` → revisar PDF/imagen en el modal borroso.<br>3) Presionar `✓ Confirmar` y luego `✅ Validar`. | 1) No permite validar sin archivo.<br>2) `👁️ Ver documento` renderiza el PDF (PDF.js), imagen o video en modal borroso con opción de descarga.<br>3) Al validar pasa a estado `Validado`. |
| **P17** | **Sincronización de contadores tras validación** | Volver a entrar como Médico y Paciente → revisar los contadores y `📊 Estado de exámenes`. | La orden validada pasa a **`Validados`** en las tarjetas del Médico (por paciente) y aparece como **`Validado`** en el Paciente. |
| **P18** | **Auditoría en MongoDB Atlas** | Revisar en MongoDB Atlas / Compass las colecciones `logins`, `invitation_codes`, `exam_orders` y `security_events`. | Existen registros de `create_patient`, `edit_*`, `block_*`, `delete_*` (con `soft_delete: true`), `verify_invitation_code`, `create_exam_order`, `upload_exam_order_file`, `view_exam_order_file` y `update_exam_order_status`. |
