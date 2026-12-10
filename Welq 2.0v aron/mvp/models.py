from datetime import date
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, model_validator


class StrictModel(BaseModel):
    model_config = ConfigDict(extra='forbid', allow_inf_nan=False, str_strip_whitespace=True)


class Login(StrictModel):
    email: str = Field(min_length=3, max_length=150)
    password: str = Field(min_length=1, max_length=200)


class MarkerInput(StrictModel):
    marker_code: Literal['demo_marker_a', 'demo_marker_b']
    value_canonical: float = Field(strict=True, ge=-10000, le=10000)
    unit_canonical: Literal['demo_unit'] = 'demo_unit'
    reference_low: float = Field(strict=True)
    reference_high: float = Field(strict=True)
    confidence: float = Field(strict=True, ge=0, le=1)

    @model_validator(mode='after')
    def valid_range(self):
        if self.reference_low >= self.reference_high:
            raise ValueError('Reference low must be below reference high')
        return self


class CreateExam(StrictModel):
    patient_id: str = Field(min_length=1, max_length=80)
    case_id: str = Field(min_length=1, max_length=80)
    title: str = Field(min_length=3, max_length=120)
    document_type: Literal['blood_panel', 'urine_panel'] = 'blood_panel'
    identity_match: Literal['match', 'unknown', 'mismatch'] = 'match'
    markers: list[MarkerInput] = Field(min_length=1, max_length=2)

    @model_validator(mode='after')
    def unique_markers(self):
        if len({m.marker_code for m in self.markers}) != len(self.markers):
            raise ValueError('Duplicate marker code')
        return self


class Correction(StrictModel):
    marker_code: Literal['demo_marker_a', 'demo_marker_b']
    value_canonical: float = Field(strict=True, ge=-10000, le=10000)
    reason: str = Field(min_length=3, max_length=160)


class ActionInput(StrictModel):
    action: Literal['confirm', 'discard', 'validate', 'reject']
    extraction_id: str = Field(min_length=1, max_length=80)
    expected_revision: int = Field(strict=True, ge=1)
    identity_confirmed: bool = False
    resolved_markers: list[str] = Field(default_factory=list, max_length=2)
    review_reason: str = Field(default='', max_length=160)
    corrections: list[Correction] = Field(default_factory=list, max_length=2)

    @model_validator(mode='after')
    def valid_edits(self):
        if self.action != 'confirm' and (self.corrections or self.resolved_markers or self.identity_confirmed):
            raise ValueError('Review fields are only accepted with confirmation')
        if len({e.marker_code for e in self.corrections}) != len(self.corrections):
            raise ValueError('Duplicate correction')
        return self


class DemoProfile(StrictModel):
    # admin/operator agregados para la demo (mismo patrón: personas sintéticas Alpha fijas).
    role: Literal["patient", "clinician", "admin", "operator"]


class DocumentReview(StrictModel):
    action: Literal['confirm', 'validate', 'error']
    expected_revision: int = Field(strict=True, ge=1)
    reason: str = Field(default='', max_length=240)


# --- Contrato de pacientes / asignación (docs/CONTRATO_API_PACIENTES_EXAMENES.md) ---
# Los identificadores lógicos no admiten espacios ni caracteres especiales: se usan
# en rutas y en índices únicos compuestos con client_id.
IDENTIFIER = r'^[A-Za-z0-9_-]{1,80}$'


class CreatePatient(StrictModel):
    """Alta de paciente. client_id NO es un campo: sale del JWT del admin.

    Nombres como first_name/last_name (modelo de datos vigente de patients), no
    full_name: así la ruta existente GET /api/patients sigue funcionando.
    """
    patient_id: str = Field(pattern=IDENTIFIER)
    first_name: str = Field(min_length=1, max_length=80)
    last_name: str = Field(min_length=1, max_length=80)
    document_id: str | None = Field(default=None, min_length=3, max_length=30)
    birth_date: date | None = None
    contact_email: str | None = Field(default=None, max_length=150,
                                      pattern=r'^[^@\s]+@[^@\s]+\.[^@\s]+$')
    contact_phone: str | None = Field(default=None, min_length=6, max_length=30)

    @model_validator(mode='after')
    def birth_date_not_in_future(self):
        if self.birth_date and self.birth_date > date.today():
            raise ValueError('birth_date cannot be in the future')
        return self


class CreateCareTeamLink(StrictModel):
    """Asignación paciente-clínico (cierra ST-027). Ambos deben existir en el client_id del token."""
    patient_id: str = Field(pattern=IDENTIFIER)
    clinician_id: str = Field(pattern=IDENTIFIER)


class CreateExamDocumentV2(StrictModel):
    """Metadatos de un examen cargado por personal clínico u operador (contrato, sección 4).

    El archivo viaja como cuerpo binario, igual que la carga existente del paciente;
    estos campos se arman desde la ruta y los headers y se validan aquí.
    """
    patient_id: str = Field(pattern=IDENTIFIER)
    origin: Literal['internal', 'external']
    origin_center: str | None = Field(default=None, min_length=2, max_length=120)  # obligatorio si external
    file_kind: Literal['pdf', 'image', 'video']
    # Tipo de examen visible en la demo. 'xray_image' = radiografía (solo imagen PNG/JPEG,
    # sin valores numéricos de referencia). Mismo nombre de campo que CreateExam.document_type.
    document_type: Literal['xray_image', 'clinical_document'] = 'clinical_document'

    @model_validator(mode='after')
    def xray_is_an_image(self):
        if self.document_type == 'xray_image' and self.file_kind != 'image':
            raise ValueError('xray_image requires a PNG or JPEG image')
        return self

    @model_validator(mode='after')
    def origin_requires_center(self):
        if self.origin == 'external' and not self.origin_center:
            raise ValueError('origin_center is required when origin is external')
        if self.origin == 'internal' and self.origin_center:
            raise ValueError('origin_center is only valid when origin is external')
        return self


class AccessCodeLogin(StrictModel):
    """Ingreso de un paciente con el código temporal que le entregó la administración."""
    access_code: str = Field(min_length=19, max_length=19, pattern=r'^[A-Za-z2-9]{4}(-[A-Za-z2-9]{4}){3}$')


class UpdatePatient(StrictModel):
    """Edición de datos básicos de un paciente por parte del administrador."""
    first_name: str = Field(min_length=1, max_length=80)
    last_name: str = Field(min_length=1, max_length=80)
    document_id: str | None = Field(default=None, max_length=30)
    contact_email: str | None = Field(default=None, max_length=150)
    contact_phone: str | None = Field(default=None, max_length=30)

    @model_validator(mode='after')
    def validate_optional_fields(self):
        if self.document_id == '':
            self.document_id = None
        if self.document_id is not None and len(self.document_id) < 3:
            raise ValueError('document_id must be at least 3 characters')
        if self.contact_email == '':
            self.contact_email = None
        if self.contact_email is not None and not re_email_match(self.contact_email):
            raise ValueError('invalid contact_email')
        if self.contact_phone == '':
            self.contact_phone = None
        if self.contact_phone is not None and len(self.contact_phone) < 6:
            raise ValueError('contact_phone must be at least 6 characters')
        return self


def re_email_match(value: str) -> bool:
    import re
    return bool(re.match(r'^[^@\s]+@[^@\s]+\.[^@\s]+$', value))


class BlockPatient(StrictModel):
    """Bloqueo o desbloqueo de un paciente por parte del administrador."""
    blocked: bool


class PatientPhoneCheck(StrictModel):
    """Paso 1 del login de paciente: verificar si el teléfono está invitado o registrado."""
    phone: str = Field(min_length=6, max_length=30)


class PatientVerifyInvitation(StrictModel):
    """Paso 2 para paciente invitado: verificar código de invitación asociado al número (vigencia 2h)."""
    phone: str = Field(min_length=6, max_length=30)
    code: str = Field(min_length=4, max_length=24)


class PatientPhoneLogin(StrictModel):
    """Paso final del login de paciente: iniciar sesión (o activar contraseña con código válido) con teléfono + contraseña."""
    phone: str = Field(min_length=6, max_length=30)
    password: str = Field(min_length=4, max_length=200)
    activate: bool = False
    invitation_code: str | None = Field(default=None, max_length=24)


class StaffRoleLogin(StrictModel):
    """Login con correo y contraseña para médico, administrador u operador contra la tabla logins."""
    role: Literal['clinician', 'admin', 'operator']
    email: str = Field(min_length=3, max_length=150)
    password: str = Field(min_length=1, max_length=200)


class CreateClinician(StrictModel):
    """Alta de médico por el administrador (crea en clinicians, users y logins)."""
    clinician_id: str = Field(pattern=IDENTIFIER)
    first_name: str = Field(min_length=1, max_length=80)
    last_name: str = Field(min_length=1, max_length=80)
    email: str = Field(max_length=150, pattern=r'^[^@\s]+@[^@\s]+\.[^@\s]+$')
    password: str = Field(min_length=6, max_length=200)
    specialty: str | None = Field(default=None, max_length=80)


class CreateOperator(StrictModel):
    """Alta de operador por el administrador (crea en users y logins)."""
    operator_id: str = Field(pattern=IDENTIFIER)
    first_name: str = Field(min_length=1, max_length=80)
    last_name: str = Field(min_length=1, max_length=80)
    email: str = Field(max_length=150, pattern=r'^[^@\s]+@[^@\s]+\.[^@\s]+$')
    password: str = Field(min_length=6, max_length=200)


class UpdateClinician(StrictModel):
    """Edición de datos de un médico por el administrador."""
    first_name: str = Field(min_length=1, max_length=80)
    last_name: str = Field(min_length=1, max_length=80)
    contact_email: str | None = Field(default=None, max_length=150)
    specialty: str | None = Field(default=None, max_length=80)

    @model_validator(mode='after')
    def validate_optional_fields(self):
        if self.contact_email == '':
            self.contact_email = None
        if self.contact_email is not None and not re_email_match(self.contact_email):
            raise ValueError('invalid contact_email')
        if self.specialty == '':
            self.specialty = None
        return self


class UpdateOperator(StrictModel):
    """Edición de datos de un operador por el administrador."""
    first_name: str = Field(min_length=1, max_length=80)
    last_name: str = Field(min_length=1, max_length=80)
    email: str = Field(max_length=150, pattern=r'^[^@\s]+@[^@\s]+\.[^@\s]+$')


class CreateExamOrder(StrictModel):
    """Solicitud/orden de examen creada por un médico para un paciente vinculado."""
    patient_id: str = Field(pattern=IDENTIFIER)
    exam_name: str = Field(min_length=2, max_length=120)
    document_type: Literal['clinical_document', 'xray_image'] = 'clinical_document'
    notes: str = Field(default='', max_length=300)


class UpdateExamOrderStatus(StrictModel):
    """Cambio de estado de una orden de examen por el operador (pending -> confirmed -> validated)."""
    status: Literal['confirmed', 'validated']
    note: str = Field(default='', max_length=240)
