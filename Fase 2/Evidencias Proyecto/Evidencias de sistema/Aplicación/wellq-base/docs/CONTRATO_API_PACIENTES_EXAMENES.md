# Contrato de API — Pacientes, asignación y exámenes (frente Vicente)

Propuesto sobre `wellq-base` (FastAPI + MongoDB, `main`), para cerrar **ST-027**
("no hay endpoint para asignar un paciente a un clínico") y cubrir el alcance
acordado con Sebastián para la entrega del 9 de diciembre. No reemplaza nada
existente en `mvp/app.py`; son rutas nuevas sobre el mismo patrón (Pydantic
`StrictModel`, JWT con `sub`, permisos por rol en `PERMISSIONS`).

Estado: **propuesta para revisión del equipo**, no implementado todavía.
Mientras no se ratifique, ningún campo aquí debe darse por cerrado.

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
  "full_name": "Nombre Apellido",
  "document_id": "12.345.678-9",
  "birth_date": "1990-05-14",
  "contact_email": "paciente@example.com"
}
```

Respuestas:
- `201` — paciente creado, devuelve el documento con `client_id` inyectado del token.
- `409 patient_already_exists` — si `(client_id, patient_id)` ya existe (índice único actual).
- `403 forbidden` — rol sin `patient:create`.
- `422` — validación Pydantic (igual que el resto de la API).

### `GET /api/v1/patients?query=<texto>` — búsqueda
Permiso: `patient:search` (`admin`) o `patient:read` (`operator`, `clinician` ve solo lo permitido por vínculo).

- Admin/operador: busca por `full_name` o `document_id` dentro de su `client_id`.
- Clínico: la ruta existente `GET /api/patients` ya filtra por vínculo (`care_team_links`); **no se toca**, se mantiene como está.

Respuesta `200`:
```json
{
  "results": [
    {"patient_id": "pac_demo_003", "full_name": "Nombre Apellido", "linked_clinician_ids": ["cli_demo_001"]}
  ]
}
```

### `GET /api/v1/patients/{patient_id}` — ficha
Permiso: `patient:read` (admin/operador), o `patient:read_assigned` (clínico, solo si existe `care_team_links` para ese par).
- `404 patient_not_found` si no existe en el `client_id` del token, **o si el clínico no tiene vínculo** (mismo código para ambos casos — no se revela si el paciente existe en otra clínica o si solo falta el vínculo, para no filtrar información entre tenants).

## 3. Asignación paciente-clínico (`care_team_links`) — cierra ST-027

### `POST /api/v1/care-team-links` — crear vínculo
Permiso: `care_team:assign` (solo `admin`).

Request:
```json
{"patient_id": "pac_demo_003", "clinician_id": "cli_demo_001"}
```
- `201` — vínculo creado (mismo índice único ya existente `client_id+clinician_id+patient_id`).
- `409 link_already_exists`.
- `404 patient_not_found` / `404 clinician_not_found` si cualquiera de los dos no existe en el `client_id` del admin.
- `403 forbidden` — rol sin `care_team:assign`.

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
- Un operador que intenta marcar `origin='internal'` → `403 forbidden` explícito,
  distinto del 422 genérico, para que el frontend pueda mostrar el mensaje correcto.

Adjuntos — tipos permitidos (hoy `mvp/documents.py` probablemente solo valida PDF/imagen, confirmar antes de implementar):
- `application/pdf`
- `image/png`, `image/jpeg`
- `video/mp4`

Reutiliza `validate_document()` existente, extendiendo la lista de MIME/extensión
permitida — **no se reescribe la validación de seguridad de archivos ya probada**,
solo se amplía la lista blanca.

## 5. Errores — convención (igual que hoy, documentada explícitamente)

| Código HTTP | `detail` | Cuándo |
|---|---|---|
| 401 | `invalid_token` / sin header | Token ausente, expirado o inválido |
| 403 | `forbidden` | Rol válido pero sin el permiso específico de la acción |
| 404 | `patient_not_found`, `clinician_not_found`, `link_not_found` | No existe en el `client_id` del token, **o existe pero sin vínculo/permiso** (mismo código, no se diferencia para no filtrar info entre tenants) |
| 409 | `*_already_exists` | Choque con índice único compuesto por `client_id` |
| 422 | validación Pydantic estándar | Payload mal formado |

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
