import hashlib
import hmac
import secrets
from datetime import datetime, timedelta, timezone
import jwt

ISSUER = 'wellq-local-mvp'
AUDIENCE = 'wellq-demo-api'
# Roles y permisos según docs/CONTRATO_API_PACIENTES_EXAMENES.md (sección 1).
# operator/admin no tienen permisos de lectura de exámenes por las rutas existentes.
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

ORDER_PERMISSIONS = {
    'patient': frozenset({'order:read_own', 'order:upload_own'}),
    'clinician': frozenset({'order:create', 'order:read_assigned'}),
    'operator': frozenset({'order:read_all', 'order:update_status', 'order:upload'}),
    'admin': frozenset({'order:read_all'}),
}


def hash_password(password):
    salt = secrets.token_hex(16)
    key = hashlib.pbkdf2_hmac('sha256', password.encode(), salt.encode(), 310000).hex()
    return f'{salt}:{key}'


def check_password(password, stored):
    salt, expected = stored.split(':', 1)
    actual = hashlib.pbkdf2_hmac('sha256', password.encode(), salt.encode(), 310000).hex()
    return hmac.compare_digest(expected, actual)


def token_for(user, secret):
    now = datetime.now(timezone.utc)
    return jwt.encode({'sub': user['_id'], 'iss': ISSUER, 'aud': AUDIENCE,
                       'iat': now, 'exp': now + timedelta(minutes=45),
                       'jti': secrets.token_hex(16)}, secret, algorithm='HS256')


def subject_from_token(token, secret):
    return jwt.decode(token, secret, algorithms=['HS256'], audience=AUDIENCE,
                      issuer=ISSUER, options={'require': ['sub', 'exp', 'iat', 'iss', 'aud', 'jti']})['sub']
