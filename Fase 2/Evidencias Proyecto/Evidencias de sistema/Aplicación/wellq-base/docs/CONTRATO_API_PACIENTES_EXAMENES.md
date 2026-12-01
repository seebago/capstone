# Contrato de API — Pacientes, asignación y exámenes (frente Vicente)

Propuesto sobre `wellq-base` (FastAPI + MongoDB, `main`), para cerrar **ST-027**
("no hay endpoint para asignar un paciente a un clínico") y cubrir el alcance
acordado con Sebastián para la entrega del 9 de diciembre. No reemplaza nada
existente en `mvp/app.py`; son rutas nuevas sobre el mismo patrón (Pydantic
`StrictModel`, JWT con `sub`, permisos por rol en `PERMISSIONS`).

Estado: **implementado en la rama `feature/patients-care-team-contract-2026-11-30`
(30-11-2026), pendiente de ratificación del equipo.** Mientras no se ratifique,
ningún campo aquí debe darse por cerrado.

Decisiones tomadas por Vicente al implementar (30-11), donde la propuesta
original no calzaba con el código existente:
- **Nombres:** `first_name` + `last_name` en vez de `full_name`, como el modelo
  vigente de `patients`; un paciente sin `first_name` rompía `GET /api/patients`.
- **Códigos de error:** se mantiene el estilo vigente en MAYÚSCULAS. Los 401, 403
  y 422 vienen de helpers compartidos y el frontend ya los traduce. Ver sección 5.
- **Carga de exámenes por personal:** ruta nueva por paciente con cuerpo binario
  y metadatos en headers. La carga del paciente no cambia. Ver sección 4.
- **video/mp4:** validación estructural mínima nueva en `validate_document`.

## 1. Roles nuevos y permisos

`mvp/security.py` hoy solo define `patient` y `clinician`. Se agregan:

```python
PERMISSIONS = {
    'patient': frozenset({'exam:read', 'exam:create', 'exam:confirm'}),
    'clinician': frozenset({
        'exam:read', 'exam:validate', 'score:read',
        'exam:create_internal',          # examen kinesiológico propio
        'exam:create_external_assigned',  # carga examen externo de paciente asignado
        'patient:read_assigned',
    }),
    'operator': frozenset({
        'exam:create_external',  # carga examen externo + indica centro de origen
        'patient:read',
    }),
    'admin': frozenset({
        'patient:create', 'patient:read', 'patient:search',
        'care_team:assign', 'care_team:read',
        'user:manage',
    }),
}
```

**Regla de aislamiento (no negociable, igual que hoy):** el `client_id` sale
siempre del JWT (`sub` → usuario → `client_id` en Mongo), nunca de un query
param, header o body. Todo filtro de Mongo lleva `client_id` compuesto en el
índice y en la consulta, igual que los endpoints ya existentes.

## 2. Pacientes — alta, búsqueda, lectura

### `POST /api/v1/patients` — alta de paciente
Permiso: `patient:create` (solo `admin`).

Request:
```json
{
  "patient_id": "pac_demo_003",
  "first_name": "Nombre",
  "last_name": "Apellido",
  "document_id": "12.345.678-9",
  "birth_date": "1990-05-14",
  "contact_email": "paciente@example.com"
}
```
Obligatorios: `patient_id` (`[A-Za-z0-9_-]{1,80}`), `first_name` y `last_name`.
Opcionales: `document_id`, `birth_date` (no futura) y `contact_email`. Cualquier
campo extra, incluido `client_id`, se rechaza con 422.

Respuestas:
- `201` — paciente creado, devuelve el documento con `client_id` inyectado del token.
- `409 PATIENT_ALREADY_EXISTS` — si `(client_id, patient_id)` ya existe (índice único actual).
- `403 PERMISSION_DENIED` — rol sin `patient:create`.
- `422` — validación Pydantic (igual que el resto de la API).

### `GET /api/v1/patients?query=<texto>` — búsqueda
Permiso: `patient:search` (`admin`) o `patient:read` (`operator`, `clinician` ve solo lo permitido por vínculo).

- Admin/operador: busca por `full_name` o `document_id` dentro de su `client_id`.
- Clínico: la ruta existente `GET /api/patients` ya filtra por vínculo (`care_team_links`); **no se toca**, se mantiene como está.

Respuesta `200`:
```json
{
  "results": [
    {"patient_id": "pac_demo_003", "first_name": "Nombre", "last_name": "Apellido", "linked_clinician_ids": ["cli_demo_001"]}
  ]
}
```

### `GET /api/v1/patients/{patient_id}` — ficha
Permiso: `patient:read` (admin/operador), o `patient:read_assigned` (clínico, solo si existe `care_team_links` para ese par).
- `404 PATIENT_NOT_FOUND` si no existe en el `client_id` del token, **o si el clínico no tiene vínculo** (mismo código para ambos casos — no se revela si el paciente existe en otra clínica o si solo falta el vínculo, para no filtrar información entre tenants).

## 3. Asignación paciente-clínico (`care_team_links`) — cierra ST-027

### `POST /api/v1/care-team-links` — crear vínculo
Permiso: `care_team:assign` (solo `admin`).

Request:
```json
{"patient_id": "pac_demo_003", "clinician_id": "cli_demo_001"}
```
- `201` — vínculo creado (mismo índice único ya existente `client_id+clinician_id+patient_id`).
- `409 LINK_ALREADY_EXISTS`.
- `404 PATIENT_NOT_FOUND` / `404 CLINICIAN_NOT_FOUND` si cualquiera de los dos no existe en el `client_id` del admin.
- `403 PERMISSION_DENIED` — rol sin `care_team:assign`.

### `GET /api/v1/care-team-links?patient_id=...` o `?clinician_id=...`
Permiso: `care_team:read` (admin).

### `DELETE /api/v1/care-team-links/{link_id}`
Permiso: `care_team:assign`. Pendiente de decidir con el equipo si se necesita para el 9-12 o queda para después (no bloquea la demo mínima: crear vínculos alcanza).

## 4. Exámenes — origen, fecha, autor (extiende `exam_documents`)

El modelo actual `CreateExam`/`exam_documents` no registra **quién creó el examen
ni desde qué centro**, solo `created_by` interno de concurrencia (`creation_key`).
Se agrega al documento (no rompe lo existente, son campos nuevos):

```python
class CreateExamDocumentV2(StrictModel):
    patient_id: str
    origin: Literal['internal', 'external']
    origin_center: str | None = Field(default=None, max_length=120)  # obligatorio si origin='external'
    file_kind: Literal['pdf', 'image', 'video']
    # ... resto de campos como hoy (title, markers si aplica)

    @model_validator(mode='after')
    def origin_requires_center(self):
        if self.origin == 'external' and not self.origin_center:
            raise ValueError('origin_center is required when origin is external')
        if self.origin == 'internal' and self.origin_center:
            raise ValueError('origin_center is only valid when origin is external')
        return self
```

Permisos por caso de uso (regla de negocio pedida por Sebastián):
- **Profesional (clinician)** crea examen `internal` para paciente de su propio
  `care_team_links`, o `external` si él mismo lo sube.
- **Operador autorizado** solo crea `external`, con `origin_center` obligatorio,
  para **cualquier paciente del `client_id`** (no necesita vínculo — es su rol).
- Un operador que intenta marcar `origin='internal'` → `403 ORIGIN_NOT_ALLOWED` explícito,
  distinto del 422 genérico, para que el frontend pueda mostrar el mensaje correcto.

**Transporte implementado:** `POST /api/v1/patients/{patient_id}/exam-documents`.
- **Cuerpo:** binario, igual que la carga del paciente.
- **Headers:**
  - `Content-Type`: `application/pdf`, `image/png`, `image/jpeg` o `video/mp4`. Define `file_kind`.
  - `X-File-Name`.
  - `X-Exam-Origin`: `internal` o `external`.
  - `X-Origin-Center`: percent-encoded, para admitir tildes.
  - `X-Document-Type` (opcional): `xray_image` para radiografía, que exige PNG o JPEG, o `clinical_document`, que es el valor por defecto.
  - `Idempotency-Key`.
- **Rechazos:** query params y headers de tenant o paciente dan 422.
- **Ruta del paciente:** `POST /api/v1/exam-documents` no cambia.
- **Respuesta:** la de `exam_documents` más `origin`, `origin_center` y `created_by_role`.

Adjuntos — tipos permitidos. Confirmado el 30-11: `validate_document()` solo
aceptaba PDF, PNG y JPEG. Se agregó `video/mp4` con una validación estructural
mínima: cajas ISO BMFF acotadas, `ftyp` con marca MP4 y `moov` presente; no
decodifica el video. Sigue el límite de 4 MB.
- `application/pdf`
- `image/png`, `image/jpeg`
- `video/mp4`

Reutiliza `validate_document()` existente, extendiendo la lista de MIME/extensión
permitida — **no se reescribe la validación de seguridad de archivos ya probada**,
solo se amplía la lista blanca.

## 4b. Agregados para la interfaz mínima de la demo (7-12-2026)

### `GET /api/v1/clinicians`
- **Permiso:** `care_team:assign` o `care_team:read` (admin).
- **Respuesta:** `{"results": [{"clinician_id", "first_name", "last_name", "clinic_id"}]}`, solo con los clínicos activos del `client_id` del token.
- **Uso:** alimenta el selector de asignación.
- **Errores:** cualquier query param da 422.

### `POST /api/v1/patients/{patient_id}/access-code` — código de ingreso del paciente
- **Permiso:** `user:manage` (admin).
- **Respuesta `201`:** `{"patient_id", "access_code": "XXXX-XXXX-XXXX-XXXX", "expires_at", "synthetic_only": true}`.
- **Cuenta:** crea la cuenta del paciente, con rol `patient` y `subject` hacia ese `patient_id`, o reutiliza la existente si ya tiene una (por ejemplo, un paciente sembrado).
- **El código:**
  - Es aleatorio (80 bits, alfabeto sin 0/O/1/I), vale 24 h y **se muestra una sola vez**.
  - En la base de datos solo queda su digest SHA-256.
  - Emitir uno nuevo invalida el anterior.
- **Errores:** `404 PATIENT_NOT_FOUND` si no existe en el tenant del admin.
- **Alcance:** es un mecanismo de **demo**. Respeta la decisión del 8-10 de no usar formulario de correo y clave; no es recuperación de contraseña ni autenticación de identidad real.

### `POST /api/session/access-code`
- **Request:** `{"access_code": "XXXX-XXXX-XXXX-XXXX"}`; acepta minúsculas.
- **Respuesta `200`:** `{"access_token", "token_type": "bearer"}`, con el JWT de esa cuenta de paciente y su `client_id`.
- **Errores:** `401 INVALID_ACCESS_CODE` si el código no existe, venció o fue reemplazado; `422` si el formato es inválido o hay campos extra.
- **Seguridad:**
  - Comparte el límite de intentos por IP con `/api/session`.
  - Audita cada intento como `login_access_code` en `security_events`, sin registrar el código.

### Demo por botones
`/api/demo/session` acepta además `admin` y `operator`, siempre con las personas sintéticas fijas de Alpha.

## 5. Errores — convención (igual que hoy, documentada explícitamente)

| Código HTTP | `detail` | Cuándo |
|---|---|---|
| 401 | `LOGIN_REQUIRED` / `INVALID_SESSION` | Token ausente, expirado o inválido |
| 403 | `PERMISSION_DENIED` | Rol válido pero sin el permiso específico de la acción |
| 403 | `ORIGIN_NOT_ALLOWED` | Rol sin permiso para el `origin` pedido (p. ej. operador con `internal`) |
| 404 | `PATIENT_NOT_FOUND`, `CLINICIAN_NOT_FOUND` | No existe en el `client_id` del token, **o existe pero sin vínculo/permiso** (mismo código, no se diferencia para no filtrar info entre tenants) |
| 409 | `PATIENT_ALREADY_EXISTS`, `LINK_ALREADY_EXISTS`, `IDEMPOTENCY_CONFLICT` | Choque con índice único compuesto por `client_id` |
| 401 | `INVALID_ACCESS_CODE` | Código de acceso inexistente, vencido o reemplazado |
| 422 | `INVALID_INPUT` (o el código de `validate_document`) | Payload mal formado |

## 6. Pruebas prioritarias (pedidas explícitamente por Sebastián)

1. Clínico de `client_id=A` no puede leer/crear examen de paciente de `client_id=B` (404, no 403 — no revela existencia).
2. Paciente sin vínculo (`care_team_links` inexistente) → clínico recibe 404 al intentar ver su ficha.
3. Operador intentando crear examen `origin='internal'` → 403 explícito.
4. Admin crea paciente, crea vínculo, clínico recién ahí puede verlo — probar el flujo de punta a punta, no solo cada endpoint aislado.
5. Los índices únicos compuestos (`client_id`+...) siguen impidiendo duplicados entre tenants distintos con el mismo `patient_id`/`clinician_id` "lógico".

## 7. Lo que falta decidir con el equipo (no se asume)

- Si `DELETE /api/v1/care-team-links/{id}` entra al alcance del 9-12 o queda como deuda técnica documentada.
- Si el campo `document_id` (RUT/cédula) del paciente debe anonimizarse en algún entorno — ver ST-004/pendientes de protección de datos, no se resuelve aquí.
- Confirmar con Aron el shape exacto de respuesta que necesita el frontend para la bandeja profesional y el visor, antes de congelar los nombres de campo de este contrato.
