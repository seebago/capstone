from contextlib import asynccontextmanager
from dataclasses import asdict, replace
from datetime import datetime, timedelta, timezone
from hashlib import sha256
from pathlib import Path
from threading import Lock
from time import monotonic
from uuid import uuid4
import secrets
import json
import mimetypes
import re
mimetypes.add_type("text/javascript", ".mjs")
import jwt
from fastapi import FastAPI, Depends, Header, HTTPException, Query, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.staticfiles import StaticFiles
from pymongo import ReturnDocument
from pymongo.errors import DuplicateKeyError, PyMongoError
from prototype.domain import Context, Extraction, Marker, RuleError, transition, score_eligibility
from .database import connect, initialize, normalize_phone, now_string
from .models import (AccessCodeLogin, ActionInput, BlockPatient, CreateCareTeamLink, CreateClinician,
                     CreateExam, CreateExamDocumentV2, CreateExamOrder, CreateOperator, CreatePatient, Login, DemoProfile,
                     DocumentReview, PatientPhoneCheck, PatientPhoneLogin, PatientVerifyInvitation,
                     StaffRoleLogin, UpdateClinician, UpdateExamOrderStatus, UpdateOperator, UpdatePatient)
from pydantic import ValidationError
from .security import ORDER_PERMISSIONS, PERMISSIONS, check_password, hash_password, subject_from_token, token_for
from .settings import Settings
from .documents import MAX_FILE_BYTES, validate_document
from .range_review import read_ranges, synthetic_pdf
from urllib.parse import quote, unquote

POLICY = {'version': 'demo-review-v1', 'confidence_threshold': 0.9}
UNITS = {'demo_marker_a': 'demo_unit', 'demo_marker_b': 'demo_unit'}
bearer = HTTPBearer(auto_error=False)


def fail(code, status=400):
    raise HTTPException(status_code=status, detail=code)


def fingerprint(value):
    return sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def require_key(key):
    if not key or not 8 <= len(key) <= 100 or not key.isascii():
        fail('IDEMPOTENCY_KEY_REQUIRED', 422)
    return key


def to_domain(ex, proposal=None):
    return Extraction(ex['client_id'], ex['patient_id'], ex['clinical_test_id'], ex['extraction_id'],
        tuple(Marker(**m) for m in ex['proposal']) if proposal is None else proposal,
        status=ex['status'], revision=ex['revision'], confirmed=tuple(Marker(**m) for m in ex['confirmed']),
        identity_match=ex['identity_match'], confirmed_by=ex['confirmed_by'], confirmed_at=ex['confirmed_at'],
        validated_by=ex['validated_by'], validated_at=ex['validated_at'])


def create_app(settings=None):
    settings = settings or Settings.load()
    @asynccontextmanager
    async def lifespan(app):
        app.state.mongo = connect(settings)
        app.state.db = app.state.mongo[settings.database]
        initialize(app.state.db, settings.demo_password)
        yield
        app.state.mongo.close()

    app = FastAPI(title='WellQ Synthetic MVP', version='0.2.0', lifespan=lifespan, docs_url=None, redoc_url=None)
    attempts, attempt_lock = {}, Lock()

    @app.middleware('http')
    async def headers(request, call_next):
        if request.headers.get('host', '').split(':')[0].lower() not in settings.allowed_hosts:
            return JSONResponse({'detail': 'LOCAL_DEMO_ONLY'}, status_code=403)
        response = await call_next(request)
        response.headers['Cache-Control'] = 'no-store'
        response.headers['X-Content-Type-Options'] = 'nosniff'
        response.headers['Content-Security-Policy'] = "default-src 'self'; style-src 'self'; script-src 'self'; img-src 'self' blob:; frame-src 'none'; worker-src 'self'; object-src 'none'; frame-ancestors 'none'; base-uri 'none'"
        return response

    @app.exception_handler(RequestValidationError)
    async def invalid_input(request, error):
        return JSONResponse({'detail': 'INVALID_INPUT'}, status_code=422)

    @app.exception_handler(PyMongoError)
    async def db_error(request, error):
        return JSONResponse({'detail': 'DATABASE_UNAVAILABLE'}, status_code=503)

    def current_user(request: Request, credentials: HTTPAuthorizationCredentials | None = Depends(bearer)):
        if not credentials:
            fail('LOGIN_REQUIRED', 401)
        try:
            subject = subject_from_token(credentials.credentials, settings.jwt_secret)
        except jwt.InvalidTokenError:
            fail('INVALID_SESSION', 401)
        user = request.app.state.db.users.find_one({'_id': subject, 'state': 'active'})
        if not user or len(user.get('roles', [])) != 1 or user['roles'][0] not in PERMISSIONS:
            fail('INVALID_SESSION', 401)
        return user

    def context_for(db, user, request):
        tenant = db.tenants.find_one({'_id': user['client_id'], 'client_id': user['client_id']})
        if not tenant:
            fail('PERMISSION_DENIED', 403)
        role = user['roles'][0]
        if user['subject']['kind'] != role:
            fail('PERMISSION_DENIED', 403)
        if role == 'patient':
            ids = {user['subject']['id']}
        elif role == 'clinician':
            ids = {r['patient_id'] for r in db.care_team_links.find({
                'client_id': user['client_id'], 'clinician_id': user['subject']['id'], 'state': 'active'})}
        else:
            # admin/operator: sin alcance de pacientes en las rutas existentes de exámenes;
            # las rutas /api/v1/patients y /api/v1/care-team-links consultan por client_id.
            ids = set()
        return Context(user['_id'], user['client_id'], role, frozenset(ids),
                       PERMISSIONS[role], frozenset(tenant['features']), request.client.host)

    def access(request, user, permission, feature='clinical_tests'):
        ctx = context_for(request.app.state.db, user, request)
        if permission not in ctx.permissions:
            fail('PERMISSION_DENIED', 403)
        if feature not in ctx.features:
            fail('FEATURE_NOT_INCLUDED', 403)
        return ctx

    def scoped_exam(db, ctx, identifier):
        ex = db.clinical_tests.find_one({'client_id': ctx.client_id, 'clinical_test_id': identifier,
                                       'patient_id': {'$in': list(ctx.patient_ids)}})
        if not ex:
            fail('NOT_FOUND', 404)
        return ex

    def public(ex):
        return {k: v for k, v in ex.items() if k not in {'_id', 'receipts', 'creation_key', 'creation_hash'}}

    @app.get('/api/health')
    def health(request: Request):
        request.app.state.mongo.admin.command('ping')
        return {'status': 'ok', 'database': 'MongoDB', 'synthetic_only': True, 'version': '0.2.0'}

    def limit_attempts(request):
        ip = request.client.host
        with attempt_lock:
            window = [t for t in attempts.get(ip, []) if monotonic() - t < 60]
            if len(window) >= 15:
                fail('TOO_MANY_ATTEMPTS', 429)
            attempts[ip] = window + [monotonic()]

    @app.post('/api/session')
    def login(body: Login, request: Request):
        limit_attempts(request)
        user = request.app.state.db.users.find_one({'email_norm': body.email.casefold(), 'state': 'active'})
        if not user or not check_password(body.password, user['password_hash']):
            fail('INVALID_CREDENTIALS', 401)
        return {'access_token': token_for(user, settings.jwt_secret), 'token_type': 'bearer'}

    @app.post('/api/auth/patient/check-phone')
    def check_patient_phone(body: PatientPhoneCheck, request: Request):
        """Paso 1 del login de paciente: valida contra la colección logins si el número está invitado o registrado."""
        limit_attempts(request)
        db = request.app.state.db
        norm = normalize_phone(body.phone)
        if len(re.sub(r'\D', '', norm)) < 6:
            fail('INVALID_INPUT', 422)
        rec = db.logins.find_one({'phone_norm': norm, 'role': 'patient'})
        if not rec or rec.get('state') == 'deleted':
            db.security_events.insert_one({'client_id': 'unknown', 'actor_id': 'anonymous',
                'action': 'check_patient_phone', 'occurred_at': now_string(),
                'origin': request.client.host, 'result': 'not_found'})
            fail('PATIENT_NOT_INVITED', 404)
        if rec.get('state') != 'active':
            db.security_events.insert_one({'client_id': rec['client_id'], 'actor_id': rec.get('user_id', 'unknown'),
                'action': 'check_patient_phone', 'occurred_at': now_string(),
                'origin': request.client.host, 'result': 'blocked'})
            fail('ACCOUNT_BLOCKED', 403)
        status = 'registered' if (rec.get('registered') and rec.get('password_hash')) else 'invited'
        db.security_events.insert_one({'client_id': rec['client_id'], 'actor_id': rec.get('user_id', 'unknown'),
            'action': 'check_patient_phone', 'occurred_at': now_string(),
            'origin': request.client.host, 'result': status})
        return {'found': True, 'status': status, 'phone': rec.get('phone', body.phone)}

    INVITATION_CODE_HOURS = 2

    def find_valid_invitation(db, phone_norm: str, code: str):
        code_norm = (code or '').strip().upper()
        if not code_norm:
            return None, 'INVALID_INVITATION_CODE'
        inv = db.invitation_codes.find_one({'phone_norm': phone_norm, 'code': code_norm, 'status': 'pending'})
        if not inv:
            return None, 'INVALID_INVITATION_CODE'
        if inv.get('expires_at', '') <= now_string():
            db.invitation_codes.update_one({'_id': inv['_id']}, {'$set': {'status': 'expired'}})
            return None, 'INVITATION_CODE_EXPIRED'
        return inv, None

    @app.post('/api/auth/patient/verify-invitation')
    def verify_patient_invitation(body: PatientVerifyInvitation, request: Request):
        """Paso 2 del login de paciente invitado: valida código de invitación (vigencia 2h) asociado a su número."""
        limit_attempts(request)
        db = request.app.state.db
        norm = normalize_phone(body.phone)
        rec = db.logins.find_one({'phone_norm': norm, 'role': 'patient'})
        if not rec or rec.get('state') == 'deleted':
            fail('PATIENT_NOT_INVITED', 404)
        if rec.get('state') != 'active':
            fail('ACCOUNT_BLOCKED', 403)
        inv, err = find_valid_invitation(db, norm, body.code)
        db.security_events.insert_one({'client_id': rec['client_id'], 'actor_id': rec.get('user_id', 'anonymous'),
            'actor_role': 'patient', 'action': 'verify_invitation_code', 'occurred_at': now_string(),
            'origin': request.client.host, 'result': 'success' if inv else (err or 'denied'),
            'target_id': rec.get('patient_id', '')})
        if not inv:
            fail(err or 'INVALID_INVITATION_CODE', 401)
        return {'verified': True, 'patient_name': inv.get('patient_name', ''),
                'phone': inv.get('phone', body.phone), 'expires_at': inv.get('expires_at')}

    @app.post('/api/auth/patient/login')
    def login_patient_phone(body: PatientPhoneLogin, request: Request):
        """Paso final del login de paciente: valida número + contraseña (o activa contraseña con código de 2h) y emite JWT."""
        limit_attempts(request)
        db = request.app.state.db
        norm = normalize_phone(body.phone)
        rec = db.logins.find_one({'phone_norm': norm, 'role': 'patient'})
        if not rec or rec.get('state') == 'deleted':
            fail('INVALID_CREDENTIALS', 401)
        if rec.get('state') != 'active':
            fail('ACCOUNT_BLOCKED', 403)
        user = db.users.find_one({'_id': rec['user_id'], 'client_id': rec['client_id'], 'state': 'active'})
        if not user:
            fail('INVALID_CREDENTIALS', 401)
        is_registered = bool(rec.get('registered') and rec.get('password_hash'))
        if not is_registered:
            if not body.activate:
                fail('PASSWORD_NOT_SET', 409)
            inv, err = find_valid_invitation(db, norm, body.invitation_code or '')
            if not inv:
                db.security_events.insert_one({'client_id': rec['client_id'], 'actor_id': user['_id'],
                    'actor_role': 'patient', 'action': 'patient_register_password', 'occurred_at': now_string(),
                    'origin': request.client.host, 'result': err or 'denied'})
                fail(err or 'INVALID_INVITATION_CODE', 401)
            pw_hash = hash_password(body.password)
            ts = now_string()
            db.logins.update_one({'_id': rec['_id']},
                {'$set': {'password_hash': pw_hash, 'registered': True, 'updated_at': ts}})
            db.users.update_one({'_id': user['_id']},
                {'$set': {'password_hash': pw_hash, 'updated_at': ts}})
            db.invitation_codes.update_one({'_id': inv['_id']},
                {'$set': {'status': 'used', 'used_at': ts}})
            db.security_events.insert_one({'client_id': rec['client_id'], 'actor_id': user['_id'],
                'actor_role': 'patient', 'action': 'patient_register_password', 'occurred_at': ts,
                'origin': request.client.host, 'result': 'success', 'target_id': rec.get('patient_id', user['_id'])})
            return {'access_token': token_for(user, settings.jwt_secret), 'token_type': 'bearer'}
        if not check_password(body.password, rec['password_hash']):
            db.security_events.insert_one({'client_id': rec['client_id'], 'actor_id': user['_id'],
                'actor_role': 'patient', 'action': 'login_patient', 'occurred_at': now_string(),
                'origin': request.client.host, 'result': 'denied'})
            fail('INVALID_CREDENTIALS', 401)
        db.security_events.insert_one({'client_id': rec['client_id'], 'actor_id': user['_id'],
            'actor_role': 'patient', 'action': 'login_patient', 'occurred_at': now_string(),
            'origin': request.client.host, 'result': 'success'})
        return {'access_token': token_for(user, settings.jwt_secret), 'token_type': 'bearer'}

    @app.post('/api/auth/staff/login')
    def login_staff_role(body: StaffRoleLogin, request: Request):
        """Login con correo y contraseña para médico, administrador u operador contra la colección logins (JWT)."""
        limit_attempts(request)
        db = request.app.state.db
        email_norm = body.email.casefold()
        rec = db.logins.find_one({'email_norm': email_norm, 'role': body.role})
        if rec and rec.get('state') == 'blocked':
            db.security_events.insert_one({'client_id': rec['client_id'],
                'actor_id': rec.get('user_id', 'anonymous'),
                'actor_role': body.role, 'action': 'login_staff', 'occurred_at': now_string(),
                'origin': request.client.host, 'result': 'blocked'})
            fail('ACCOUNT_BLOCKED', 403)
        if not rec or rec.get('state') != 'active' or not rec.get('password_hash'):
            db.security_events.insert_one({'client_id': rec['client_id'] if rec else 'unknown',
                'actor_id': rec.get('user_id', 'anonymous') if rec else 'anonymous',
                'actor_role': body.role, 'action': 'login_staff', 'occurred_at': now_string(),
                'origin': request.client.host, 'result': 'denied'})
            fail('INVALID_CREDENTIALS', 401)
        if not check_password(body.password, rec['password_hash']):
            db.security_events.insert_one({'client_id': rec['client_id'], 'actor_id': rec['user_id'],
                'actor_role': body.role, 'action': 'login_staff', 'occurred_at': now_string(),
                'origin': request.client.host, 'result': 'denied'})
            fail('INVALID_CREDENTIALS', 401)
        user = db.users.find_one({'_id': rec['user_id'], 'client_id': rec['client_id'],
                                  'state': 'active', 'roles': body.role})
        if not user:
            fail('INVALID_CREDENTIALS', 401)
        db.security_events.insert_one({'client_id': rec['client_id'], 'actor_id': user['_id'],
            'actor_role': body.role, 'action': 'login_staff', 'occurred_at': now_string(),
            'origin': request.client.host, 'result': 'success'})
        return {'access_token': token_for(user, settings.jwt_secret), 'token_type': 'bearer'}

    ACCESS_CODE_ALPHABET = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789'  # sin 0/O/1/I para dictarlo sin errores
    ACCESS_CODE_HOURS = 24

    def access_code_digest(code):
        return sha256(code.strip().upper().encode()).hexdigest()

    @app.post('/api/session/access-code')
    def login_with_access_code(body: AccessCodeLogin, request: Request):
        """Ingreso de paciente con código temporal emitido por la administración (demo)."""
        limit_attempts(request)
        db = request.app.state.db
        user = db.users.find_one({'access_code_digest': access_code_digest(body.access_code),
                                  'state': 'active', 'roles': ['patient']})
        valid = bool(user) and user.get('access_code_expires_at', '') > now_string()
        db.security_events.insert_one({'client_id': user['client_id'] if user else 'unknown',
            'actor_id': user['_id'] if user else 'anonymous', 'action': 'login_access_code',
            'occurred_at': now_string(), 'origin': request.client.host,
            'result': 'success' if valid else 'denied'})  # nunca se registra el código
        if not valid:
            fail('INVALID_ACCESS_CODE', 401)
        return {'access_token': token_for(user, settings.jwt_secret), 'token_type': 'bearer'}

    @app.post('/api/demo/session')
    def demo_session(body: DemoProfile, request: Request):
        if not settings.demo_role_access:
            fail('DEMO_ACCESS_DISABLED', 404)
        # Fixed synthetic Alpha personas (one per role), never an arbitrary user or tenant selector.
        user = request.app.state.db.users.find_one({'_id': 'user_' + body.role + '_alpha',
            'client_id': 'demo_alpha', 'state': 'active', 'roles': [body.role],
            'subject.kind': body.role, 'subject.id': body.role + '_alpha'})
        if not user:
            fail('DEMO_PROFILE_UNAVAILABLE', 403)
        request.app.state.db.security_events.insert_one({'client_id': 'demo_alpha',
            'actor_id': user['_id'], 'action': 'select_demo_profile', 'occurred_at': now_string(),
            'origin': request.client.host, 'result': 'success', 'synthetic_only': True})
        return {'access_token': token_for(user, settings.jwt_secret), 'token_type': 'bearer',
                'synthetic_only': True}

    @app.get('/api/me')
    def me(request: Request, user=Depends(current_user)):
        db = request.app.state.db
        ctx = context_for(db, user, request)
        first_name = user.get('first_name', '')
        last_name = user.get('last_name', '')
        email = user.get('email', '')
        phone = None
        birth_date = None
        age = None
        if ctx.role == 'patient':
            pat = db.patients.find_one({'client_id': ctx.client_id, 'patient_id': user['subject']['id']})
            if pat:
                first_name = pat.get('first_name', first_name)
                last_name = pat.get('last_name', last_name)
                email = (pat.get('contact') or {}).get('email') or email
                phone = (pat.get('contact') or {}).get('phone') or None
                birth_date = pat.get('birth_date')
        elif ctx.role == 'clinician':
            clin = db.clinicians.find_one({'client_id': ctx.client_id, 'clinician_id': user['subject']['id']})
            if clin:
                first_name = clin.get('first_name', first_name)
                last_name = clin.get('last_name', last_name)
                email = (clin.get('contact') or {}).get('email') or email
        if not phone:
            login_rec = db.logins.find_one({'client_id': ctx.client_id, 'user_id': user['_id']})
            if login_rec:
                phone = login_rec.get('phone')
        if birth_date:
            try:
                dob = datetime.fromisoformat(str(birth_date)[:10]).date()
                today = datetime.now(timezone.utc).date()
                age = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
            except ValueError:
                age = None
        return {'email': email, 'role': ctx.role, 'client_id': ctx.client_id,
                'first_name': first_name, 'last_name': last_name, 'phone': phone,
                'birth_date': birth_date, 'age': age,
                'features': sorted(ctx.features), 'review_policy': POLICY, 'synthetic_only': True}

    @app.get('/api/patients')
    def patients(request: Request, user=Depends(current_user)):
        ctx = access(request, user, 'exam:read')
        db = request.app.state.db
        return [{'patient_id': p['patient_id'], 'first_name': p['first_name'], 'last_name': p['last_name'],
                 'contact': p.get('contact', {}), 'ids': p.get('ids', {}),
                 'cases': list(db.cases.find({'client_id': ctx.client_id, 'patient_id': p['patient_id']}, {'_id': 0}))}
                for p in db.patients.find({'client_id': ctx.client_id,
                                           'patient_id': {'$in': list(ctx.patient_ids)},
                                           'state': {'$ne': 'deleted'}})]

    def public_document(doc):
        return {**{k: doc[k] for k in ('document_id', 'patient_id', 'filename', 'content_type',
                'size_bytes', 'status', 'created_at', 'audit')},
                'revision': doc.get('revision', 1), 'review_reason': doc.get('review_reason', ''),
                'updated_at': doc.get('updated_at', doc['created_at']),
                'origin': doc.get('origin'), 'origin_center': doc.get('origin_center'),
                'created_by_role': doc.get('created_by_role'), 'document_type': doc.get('document_type')}

    def document_scope(ctx, user):
        scope = {'client_id': ctx.client_id, 'patient_id': {'$in': list(ctx.patient_ids)}}
        if ctx.role == 'clinician':
            scope['clinician_ids'] = user['subject']['id']
        return scope

    @app.post('/api/v1/exam-documents', status_code=201)
    async def upload_document(request: Request, user=Depends(current_user),
                              idempotency_key: str | None = Header(default=None),
                              x_file_name: str | None = Header(default=None)):
        # Raw binary body: no patient, tenant, clinician or destination fields are accepted.
        ctx = access(request, user, 'exam:create')
        key, db = require_key(idempotency_key), request.app.state.db
        if request.query_params or any(h in request.headers for h in ('x-client-id', 'x-patient-id', 'x-clinician-id')):
            fail('INVALID_INPUT', 422)
        patient_id = user['subject']['id']
        links = list(db.care_team_links.find({'client_id': ctx.client_id,
                     'patient_id': patient_id, 'state': 'active'}))
        clinicians = {link['clinician_id'] for link in links if db.clinicians.find_one({
            'client_id': ctx.client_id, 'clinician_id': link['clinician_id'], 'state': 'active'})}
        if not clinicians:
            fail('NO_TREATING_CLINICIAN', 409)
        data = bytearray()
        async for chunk in request.stream():
            if len(data) + len(chunk) > MAX_FILE_BYTES:
                fail('FILE_TOO_LARGE', 413)
            data.extend(chunk)
        content = bytes(data)
        try:
            filename, media_type = validate_document(x_file_name, request.headers.get('content-type', ''), content)
        except ValueError as error:
            fail(str(error), 422)
        digest = fingerprint({'filename': filename, 'sha256': sha256(content).hexdigest()})
        lookup = {'client_id': ctx.client_id, 'created_by': ctx.actor_id, 'creation_key': key}
        def replay(existing):
            if existing['creation_hash'] != digest:
                fail('IDEMPOTENCY_CONFLICT', 409)
            return public_document(existing)
        existing = db.exam_documents.find_one(lookup)
        if existing:
            return replay(existing)
        identifier, timestamp = uuid4().hex, now_string()
        event = {'actor_id': ctx.actor_id, 'action': 'upload_document', 'occurred_at': timestamp,
                 'origin': ctx.origin, 'result': 'success', 'target_id': identifier}
        document = {'_id': identifier, 'document_id': identifier, 'client_id': ctx.client_id,
                    'patient_id': patient_id, 'clinician_ids': sorted(clinicians), 'filename': filename,
                    'content_type': media_type, 'size_bytes': len(content), 'content': content,
                    'status': 'received', 'revision': 1, 'updated_at': timestamp, 'review_reason': '',
                    'created_at': timestamp, 'created_by': ctx.actor_id,
                    'creation_key': key, 'creation_hash': digest, 'audit': [event]}
        try:
            db.exam_documents.insert_one(document)
        except DuplicateKeyError:
            return replay(db.exam_documents.find_one(lookup))
        staff_event(db, ctx, 'upload_document', identifier, 'success',
                    {'patient_id': patient_id, 'filename': filename, 'actor_role': ctx.role})
        return public_document(document)

    @app.get('/api/v1/exam-documents')
    def documents(request: Request, user=Depends(current_user)):
        ctx = access(request, user, 'exam:read')
        return [public_document(doc) for doc in request.app.state.db.exam_documents.find(
            document_scope(ctx, user), {'content': 0}).sort('created_at', -1)]

    @app.patch('/api/v1/exam-documents/{identifier}/review')
    def review_document(identifier: str, body: DocumentReview, request: Request,
                        user=Depends(current_user), idempotency_key: str | None = Header(default=None)):
        ctx = access(request, user, 'exam:validate')
        db, key = request.app.state.db, ctx.actor_id + ':' + require_key(idempotency_key)
        scope = {**document_scope(ctx, user), 'document_id': identifier}
        doc = db.exam_documents.find_one(scope, {'content': 0})
        if not doc:
            fail('NOT_FOUND', 404)
        digest = fingerprint(body.model_dump())
        def replay(document):
            for receipt in document.get('review_receipts', []):
                if receipt['key'] == key:
                    if receipt['hash'] != digest:
                        fail('IDEMPOTENCY_CONFLICT', 409)
                    return receipt['result']
            return None
        previous = replay(doc)
        if previous:
            return previous
        if body.expected_revision != doc.get('revision', 1):
            fail('REVISION_CONFLICT', 409)
        allowed = {'received': {'confirm', 'error'}, 'confirmed': {'validate', 'error'}}
        if body.action not in allowed.get(doc['status'], set()):
            fail('INVALID_TRANSITION', 409)
        if body.action == 'error' and len(body.reason.strip()) < 3:
            fail('REVIEW_REASON_REQUIRED', 422)
        new_status = {'confirm': 'confirmed', 'validate': 'validated', 'error': 'error'}[body.action]
        timestamp = now_string()
        result = {'document_id': identifier, 'status': new_status, 'revision': body.expected_revision + 1}
        event = {'actor_id': ctx.actor_id, 'action': 'document_' + body.action, 'occurred_at': timestamp,
                 'origin': ctx.origin, 'result': 'success', 'target_id': identifier,
                 'from_status': doc['status'], 'to_status': new_status, 'reason': body.reason}
        revision = {'revision': body.expected_revision} if 'revision' in doc else {'revision': {'$exists': False}}
        changed = db.exam_documents.find_one_and_update({**scope, **revision, 'status': doc['status']},
            {'$set': {'status': new_status, 'revision': result['revision'], 'updated_at': timestamp,
                      'review_reason': body.reason},
             '$push': {'audit': event, 'review_receipts': {'key': key, 'hash': digest, 'result': result}}},
            return_document=ReturnDocument.AFTER, projection={'content': 0})
        if not changed:
            current = db.exam_documents.find_one(scope, {'content': 0})
            previous = replay(current) if current else None
            if previous:
                return previous
            fail('REVISION_CONFLICT', 409)
        return result

    # --- Contrato de pacientes y asignación (docs/CONTRATO_API_PACIENTES_EXAMENES.md) ---
    # client_id sale SIEMPRE del usuario del JWT (ctx.client_id); nunca de query, header o body.
    def staff_access(request, user, *permissions):
        """Como access(), pero basta con tener uno de los permisos indicados."""
        ctx = context_for(request.app.state.db, user, request)
        if not ctx.permissions & set(permissions):
            fail('PERMISSION_DENIED', 403)
        if 'clinical_tests' not in ctx.features:
            fail('FEATURE_NOT_INCLUDED', 403)
        return ctx

    def staff_event(db, ctx, action, target_id, result='success', details=None):
        # Auditoría de cinco dimensiones: quién, qué, cuándo, desde dónde, resultado (+ detalles).
        entry = {'client_id': ctx.client_id, 'actor_id': ctx.actor_id, 'actor_role': ctx.role,
                 'action': action, 'occurred_at': now_string(), 'origin': ctx.origin,
                 'result': result, 'target_id': target_id}
        if details:
            entry['details'] = details
        db.security_events.insert_one(entry)

    def linked_clinicians(db, client_id, patient_id):
        return sorted(r['clinician_id'] for r in db.care_team_links.find(
            {'client_id': client_id, 'patient_id': patient_id, 'state': 'active'}, {'clinician_id': 1}))

    def public_patient(db, p):
        ids = p.get('ids', {}) or {}
        doc_id = ids.get('document_id') or ids.get('national_id')
        return {'patient_id': p['patient_id'], 'first_name': p['first_name'], 'last_name': p['last_name'],
                'document_id': doc_id, 'birth_date': p.get('birth_date'),
                'contact_email': p.get('contact', {}).get('email') or None,
                'contact_phone': p.get('contact', {}).get('phone') or None,
                'state': p.get('state', 'active'),
                'created_at': p.get('created_at'), 'updated_at': p.get('updated_at'),
                'linked_clinician_ids': linked_clinicians(db, p['client_id'], p['patient_id'])}

    def sync_patient_login(db, client_id, patient_id, first_name, last_name, phone, timestamp):
        """Crea o actualiza el registro invitado del paciente en la colección logins."""
        if not phone:
            return
        norm = normalize_phone(phone)
        if len(re.sub(r'\D', '', norm)) < 6:
            return
        account = db.users.find_one({'client_id': client_id, 'roles': ['patient'],
                                     'subject.kind': 'patient', 'subject.id': patient_id})
        if not account:
            email = f'{patient_id}.{client_id}@acceso.wellq.test'.lower()
            user_id = 'user_patient_' + uuid4().hex
            db.users.insert_one({'_id': user_id, 'client_id': client_id,
                'email': email, 'email_norm': email,
                'password_hash': hash_password(secrets.token_urlsafe(32)),
                'roles': ['patient'], 'state': 'active', 'first_name': first_name,
                'last_name': last_name, 'subject': {'kind': 'patient', 'id': patient_id},
                'created_at': timestamp, 'updated_at': timestamp})
        else:
            user_id = account['_id']
        existing_login = db.logins.find_one({'client_id': client_id, 'user_id': user_id})
        if existing_login:
            db.logins.update_one({'_id': existing_login['_id']},
                {'$set': {'phone': phone, 'phone_norm': norm, 'updated_at': timestamp}})
        else:
            db.logins.insert_one({'_id': 'login_' + uuid4().hex, 'client_id': client_id,
                'user_id': user_id, 'patient_id': patient_id, 'role': 'patient',
                'phone': phone, 'phone_norm': norm, 'password_hash': None,
                'invited': True, 'registered': False, 'state': 'active',
                'created_at': timestamp, 'updated_at': timestamp})

    def create_invitation_code_record(db, ctx, patient_id, patient_name, phone):
        """Genera un código de invitación con vigencia de 2 horas en la colección invitation_codes."""
        norm = normalize_phone(phone)
        ts = now_string()
        expires = (datetime.now(timezone.utc) + timedelta(hours=INVITATION_CODE_HOURS)).isoformat()
        db.invitation_codes.update_many(
            {'client_id': ctx.client_id, 'patient_id': patient_id, 'status': 'pending'},
            {'$set': {'status': 'superseded', 'updated_at': ts}})
        code = '-'.join(''.join(secrets.choice(ACCESS_CODE_ALPHABET) for _ in range(4)) for _ in range(2))
        doc = {'_id': 'inv_' + uuid4().hex, 'client_id': ctx.client_id, 'patient_id': patient_id,
               'patient_name': patient_name, 'phone': phone, 'phone_norm': norm, 'code': code,
               'status': 'pending', 'created_by': ctx.actor_id, 'created_at': ts,
               'expires_at': expires, 'used_at': None}
        db.invitation_codes.insert_one(doc)
        staff_event(db, ctx, 'create_invitation_code', patient_id, 'success',
                    {'phone': phone, 'expires_at': expires})
        return doc

    @app.post('/api/v1/patients', status_code=201)
    def create_patient(body: CreatePatient, request: Request, user=Depends(current_user)):
        ctx = staff_access(request, user, 'patient:create')
        db, timestamp = request.app.state.db, now_string()
        patient = {'_id': uuid4().hex, 'client_id': ctx.client_id, 'patient_id': body.patient_id,
                   'first_name': body.first_name, 'last_name': body.last_name,
                   'contact': {'email': body.contact_email or '', 'phone': body.contact_phone or ''},
                   'ids': {'document_id': body.document_id} if body.document_id else {},
                   'birth_date': body.birth_date.isoformat() if body.birth_date else None,
                   'metadata': {'source': 'admin_api', 'created_by': ctx.actor_id},
                   'state': 'active', 'status': 'active', 'created_at': timestamp, 'updated_at': timestamp}
        try:
            # Índice único existente (client_id, patient_id): el mismo id lógico en otro tenant no choca.
            db.patients.insert_one(patient)
        except DuplicateKeyError:
            staff_event(db, ctx, 'create_patient', body.patient_id, 'conflict')
            fail('PATIENT_ALREADY_EXISTS', 409)
        inv_doc = None
        try:
            sync_patient_login(db, ctx.client_id, body.patient_id, body.first_name, body.last_name,
                               body.contact_phone, timestamp)
            if body.contact_phone:
                full_name = f'{body.first_name} {body.last_name}'.strip()
                inv_doc = create_invitation_code_record(db, ctx, body.patient_id, full_name, body.contact_phone)
        except DuplicateKeyError:
            fail('PHONE_ALREADY_EXISTS', 409)
        staff_event(db, ctx, 'create_patient', body.patient_id)
        out = public_patient(db, patient)
        if inv_doc:
            out['invitation_code'] = inv_doc['code']
            out['invitation_expires_at'] = inv_doc['expires_at']
        return out

    @app.post('/api/v1/patients/{patient_id}/invitation-code', status_code=201)
    def issue_invitation_code(patient_id: str, request: Request, user=Depends(current_user)):
        """Emite un nuevo código de invitación de 2 horas para un paciente con teléfono registrado."""
        ctx = staff_access(request, user, 'user:manage')
        db = request.app.state.db
        pat = db.patients.find_one({'client_id': ctx.client_id, 'patient_id': patient_id, 'state': 'active'})
        if not pat:
            fail('PATIENT_NOT_FOUND', 404)
        phone = (pat.get('contact') or {}).get('phone') or ''
        if not phone:
            fail('PHONE_REQUIRED', 422)
        full_name = f"{pat.get('first_name', '')} {pat.get('last_name', '')}".strip()
        sync_patient_login(db, ctx.client_id, patient_id, pat.get('first_name', ''), pat.get('last_name', ''),
                           phone, now_string())
        inv_doc = create_invitation_code_record(db, ctx, patient_id, full_name, phone)
        return {'patient_id': patient_id, 'patient_name': full_name, 'phone': phone,
                'invitation_code': inv_doc['code'], 'expires_at': inv_doc['expires_at']}

    @app.get('/api/v1/patients')
    def search_patients(request: Request, user=Depends(current_user),
                        query: str = Query(default='', max_length=80)):
        # Distinta de GET /api/patients (clínico, filtrada por vínculo), que no se modifica.
        ctx = staff_access(request, user, 'patient:search', 'patient:read')
        if set(request.query_params) - {'query'}:
            fail('INVALID_INPUT', 422)  # p. ej. ?client_id=: el tenant nunca viene del cliente
        db = request.app.state.db
        filters = [{'client_id': ctx.client_id}, {'state': {'$ne': 'deleted'}}]
        for word in query.split():
            pattern = {'$regex': re.escape(word), '$options': 'i'}
            filters.append({'$or': [{'first_name': pattern}, {'last_name': pattern},
                                    {'ids.document_id': pattern}, {'ids.national_id': pattern},
                                    {'contact.email': pattern}, {'patient_id': pattern}]})
        found = db.patients.find({'$and': filters}).sort([('last_name', 1), ('first_name', 1)]).limit(50)
        return {'results': [public_patient(db, p) for p in found]}

    def visible_patient(db, ctx, patient_id, subject_id):
        """Paciente del tenant del token que este rol puede ver, o 404 PATIENT_NOT_FOUND.

        Mismo 404 si no existe, si es de otro client_id o si el clínico no tiene
        vínculo activo: no se revela la existencia del paciente.
        """
        patient = db.patients.find_one({'client_id': ctx.client_id, 'patient_id': patient_id,
                                        'state': {'$ne': 'deleted'}})
        if patient and 'patient:read' not in ctx.permissions:
            # Clínico (patient:read_assigned): solo con vínculo activo en care_team_links.
            linked = db.care_team_links.find_one({'client_id': ctx.client_id, 'patient_id': patient_id,
                'clinician_id': subject_id, 'state': 'active'})
            patient = patient if linked else None
        if not patient:
            fail('PATIENT_NOT_FOUND', 404)
        return patient

    @app.get('/api/v1/patients/{patient_id}')
    def read_patient(patient_id: str, request: Request, user=Depends(current_user)):
        ctx = staff_access(request, user, 'patient:read', 'patient:read_assigned')
        db = request.app.state.db
        return public_patient(db, visible_patient(db, ctx, patient_id, user['subject']['id']))

    @app.patch('/api/v1/patients/{patient_id}')
    def update_patient(patient_id: str, body: UpdatePatient, request: Request, user=Depends(current_user)):
        """Edición de datos del paciente por el administrador, registrada en auditoría."""
        ctx = staff_access(request, user, 'user:manage')
        db, timestamp = request.app.state.db, now_string()
        existing = db.patients.find_one({'client_id': ctx.client_id, 'patient_id': patient_id,
                                         'state': {'$ne': 'deleted'}})
        if not existing:
            fail('PATIENT_NOT_FOUND', 404)
        new_ids = dict(existing.get('ids') or {})
        if body.document_id:
            new_ids['document_id'] = body.document_id
            new_ids.pop('national_id', None)
        else:
            new_ids.pop('document_id', None)
            new_ids.pop('national_id', None)
        new_contact = dict(existing.get('contact') or {})
        new_contact['email'] = body.contact_email or ''
        if body.contact_phone is not None:
            new_contact['phone'] = body.contact_phone
        update_fields = {'first_name': body.first_name, 'last_name': body.last_name,
                         'ids': new_ids, 'contact': new_contact, 'updated_at': timestamp}
        updated = db.patients.find_one_and_update(
            {'_id': existing['_id'], 'client_id': ctx.client_id},
            {'$set': update_fields}, return_document=ReturnDocument.AFTER)
        db.users.update_many(
            {'client_id': ctx.client_id, 'subject.kind': 'patient', 'subject.id': patient_id},
            {'$set': {'first_name': body.first_name, 'last_name': body.last_name, 'updated_at': timestamp}})
        if body.contact_phone:
            try:
                sync_patient_login(db, ctx.client_id, patient_id, body.first_name, body.last_name,
                                   body.contact_phone, timestamp)
            except DuplicateKeyError:
                fail('PHONE_ALREADY_EXISTS', 409)
        staff_event(db, ctx, 'edit_patient', patient_id, 'success',
                    {'first_name': body.first_name, 'last_name': body.last_name,
                     'document_id': body.document_id, 'contact_email': body.contact_email,
                     'contact_phone': body.contact_phone})
        return public_patient(db, updated)

    @app.patch('/api/v1/patients/{patient_id}/block')
    def block_patient(patient_id: str, body: BlockPatient, request: Request, user=Depends(current_user)):
        """Bloquea o desbloquea un paciente en el tenant del administrador, con auditoría."""
        ctx = staff_access(request, user, 'user:manage')
        db, timestamp = request.app.state.db, now_string()
        existing = db.patients.find_one({'client_id': ctx.client_id, 'patient_id': patient_id,
                                         'state': {'$ne': 'deleted'}})
        if not existing:
            fail('PATIENT_NOT_FOUND', 404)
        next_state = 'blocked' if body.blocked else 'active'
        updated = db.patients.find_one_and_update(
            {'_id': existing['_id'], 'client_id': ctx.client_id},
            {'$set': {'state': next_state, 'status': next_state, 'updated_at': timestamp}},
            return_document=ReturnDocument.AFTER)
        db.users.update_many(
            {'client_id': ctx.client_id, 'subject.kind': 'patient', 'subject.id': patient_id},
            {'$set': {'state': next_state, 'updated_at': timestamp}})
        db.logins.update_many(
            {'client_id': ctx.client_id, 'patient_id': patient_id},
            {'$set': {'state': next_state, 'updated_at': timestamp}})
        staff_event(db, ctx, 'block_patient' if body.blocked else 'unblock_patient',
                    patient_id, 'success', {'state': next_state})
        return public_patient(db, updated)

    @app.delete('/api/v1/patients/{patient_id}')
    def soft_delete_patient(patient_id: str, request: Request, user=Depends(current_user)):
        """Eliminación lógica (soft-delete): oculta del frontend pero conserva el registro en MongoDB."""
        ctx = staff_access(request, user, 'user:manage')
        db, timestamp = request.app.state.db, now_string()
        existing = db.patients.find_one({'client_id': ctx.client_id, 'patient_id': patient_id,
                                         'state': {'$ne': 'deleted'}})
        if not existing:
            fail('PATIENT_NOT_FOUND', 404)
        db.patients.update_one(
            {'_id': existing['_id'], 'client_id': ctx.client_id},
            {'$set': {'state': 'deleted', 'status': 'deleted',
                      'deleted_at': timestamp, 'deleted_by': ctx.actor_id, 'updated_at': timestamp}})
        db.users.update_many(
            {'client_id': ctx.client_id, 'subject.kind': 'patient', 'subject.id': patient_id},
            {'$set': {'state': 'deleted', 'updated_at': timestamp}})
        db.logins.update_many(
            {'client_id': ctx.client_id, 'patient_id': patient_id},
            {'$set': {'state': 'deleted', 'updated_at': timestamp}})
        staff_event(db, ctx, 'delete_patient', patient_id, 'success', {'soft_delete': True})
        return {'patient_id': patient_id, 'state': 'deleted', 'soft_deleted': True}

    def public_link(link):
        return {'link_id': link.get('link_id', link['_id']), 'patient_id': link['patient_id'],
                'clinician_id': link['clinician_id'], 'clinic_id': link.get('clinic_id'),
                'state': link.get('state', 'active'), 'created_at': link.get('created_at')}

    @app.post('/api/v1/care-team-links', status_code=201)
    def create_link(body: CreateCareTeamLink, request: Request, user=Depends(current_user)):
        ctx = staff_access(request, user, 'care_team:assign')
        db = request.app.state.db
        if not db.patients.find_one({'client_id': ctx.client_id, 'patient_id': body.patient_id, 'state': 'active'}):
            fail('PATIENT_NOT_FOUND', 404)
        clinician = db.clinicians.find_one({'client_id': ctx.client_id, 'clinician_id': body.clinician_id,
                                            'state': 'active'})
        if not clinician:
            fail('CLINICIAN_NOT_FOUND', 404)
        identifier, timestamp = uuid4().hex, now_string()
        link = {'_id': identifier, 'link_id': identifier, 'client_id': ctx.client_id,
                'clinic_id': clinician.get('clinic_id'), 'clinician_id': body.clinician_id,
                'patient_id': body.patient_id, 'state': 'active', 'created_by': ctx.actor_id,
                'created_at': timestamp, 'updated_at': timestamp}
        try:
            # Índice único existente (client_id, clinician_id, patient_id).
            db.care_team_links.insert_one(link)
        except DuplicateKeyError:
            staff_event(db, ctx, 'assign_care_team', body.patient_id, 'conflict')
            fail('LINK_ALREADY_EXISTS', 409)
        staff_event(db, ctx, 'assign_care_team', identifier)
        return public_link(link)

    @app.post('/api/v1/patients/{patient_id}/access-code', status_code=201)
    def issue_access_code(patient_id: str, request: Request, user=Depends(current_user)):
        """Crea (o reutiliza) la cuenta de paciente y emite un código temporal de ingreso.

        El código se muestra UNA sola vez en esta respuesta; en la BD solo queda su
        digest SHA-256 (es aleatorio de 80 bits, así que no hace falta un hash lento).
        Emitir uno nuevo invalida el anterior.
        """
        ctx = staff_access(request, user, 'user:manage')
        db = request.app.state.db
        patient = db.patients.find_one({'client_id': ctx.client_id, 'patient_id': patient_id, 'state': 'active'})
        if not patient:
            fail('PATIENT_NOT_FOUND', 404)
        code = '-'.join(''.join(secrets.choice(ACCESS_CODE_ALPHABET) for _ in range(4)) for _ in range(4))
        expires = (datetime.now(timezone.utc) + timedelta(hours=ACCESS_CODE_HOURS)).isoformat()
        access = {'access_code_digest': access_code_digest(code), 'access_code_expires_at': expires,
                  'access_code_issued_by': ctx.actor_id, 'updated_at': now_string()}
        account = db.users.find_one({'client_id': ctx.client_id, 'roles': ['patient'],
                                     'subject.kind': 'patient', 'subject.id': patient_id})
        if account:
            db.users.update_one({'_id': account['_id'], 'client_id': ctx.client_id}, {'$set': access})
        else:
            email = f'{patient_id}.{ctx.client_id}@acceso.wellq.test'.lower()
            db.users.insert_one({'_id': 'user_patient_' + uuid4().hex, 'client_id': ctx.client_id,
                'email': email, 'email_norm': email,
                'password_hash': hash_password(secrets.token_urlsafe(32)),  # sin clave utilizable
                'roles': ['patient'], 'state': 'active', 'first_name': patient['first_name'],
                'last_name': patient['last_name'], 'subject': {'kind': 'patient', 'id': patient_id},
                'created_at': now_string(), **access})
        staff_event(db, ctx, 'issue_access_code', patient_id)
        return {'patient_id': patient_id, 'access_code': code, 'expires_at': expires, 'synthetic_only': True}

    @app.get('/api/v1/clinicians')
    def list_clinicians(request: Request, user=Depends(current_user)):
        """Clínicos no eliminados del client_id del token, para la gestión del administrador."""
        ctx = staff_access(request, user, 'care_team:assign', 'care_team:read')
        if request.query_params:
            fail('INVALID_INPUT', 422)
        found = request.app.state.db.clinicians.find(
            {'client_id': ctx.client_id, 'state': {'$ne': 'deleted'}}
        ).sort([('last_name', 1), ('first_name', 1)]).limit(200)
        return {'results': [{'clinician_id': c['clinician_id'], 'first_name': c.get('first_name', ''),
                             'last_name': c.get('last_name', ''), 'clinic_id': c.get('clinic_id'),
                             'contact_email': (c.get('contact') or {}).get('email') or None,
                             'specialties': c.get('specialties', []), 'state': c.get('state', 'active'),
                             'validated': bool(c.get('validated', False)), 'created_at': c.get('created_at')}
                            for c in found]}

    @app.post('/api/v1/clinicians', status_code=201)
    def create_clinician(body: CreateClinician, request: Request, user=Depends(current_user)):
        """Alta de médico por el administrador: guarda en clinicians, users y logins, con auditoría."""
        ctx = staff_access(request, user, 'user:manage')
        db, timestamp = request.app.state.db, now_string()
        email_norm = body.email.casefold()
        if db.users.find_one({'email_norm': email_norm}) or db.logins.find_one({'email_norm': email_norm}):
            staff_event(db, ctx, 'create_clinician', body.clinician_id, 'conflict')
            fail('EMAIL_ALREADY_EXISTS', 409)
        clinic = db.clinics.find_one({'client_id': ctx.client_id, 'state': 'active'})
        clinic_id = clinic['clinic_id'] if clinic else f'clinic_{ctx.client_id}'
        specialties = [body.specialty] if body.specialty else []
        clinician = {'_id': uuid4().hex, 'client_id': ctx.client_id, 'clinician_id': body.clinician_id,
                     'first_name': body.first_name, 'last_name': body.last_name,
                     'clinic_id': clinic_id, 'clinic_ids': [clinic_id],
                     'contact': {'email': body.email}, 'specialties': specialties,
                     'state': 'active', 'validated': True, 'created_at': timestamp, 'updated_at': timestamp}
        try:
            db.clinicians.insert_one(clinician)
        except DuplicateKeyError:
            staff_event(db, ctx, 'create_clinician', body.clinician_id, 'conflict')
            fail('CLINICIAN_ALREADY_EXISTS', 409)
        pw_hash = hash_password(body.password)
        user_id = 'user_clinician_' + uuid4().hex
        db.users.insert_one({'_id': user_id, 'client_id': ctx.client_id, 'email': body.email,
                             'email_norm': email_norm, 'password_hash': pw_hash, 'roles': ['clinician'],
                             'state': 'active', 'first_name': body.first_name, 'last_name': body.last_name,
                             'subject': {'kind': 'clinician', 'id': body.clinician_id},
                             'created_at': timestamp, 'updated_at': timestamp})
        db.logins.insert_one({'_id': 'login_' + uuid4().hex, 'client_id': ctx.client_id, 'user_id': user_id,
                              'role': 'clinician', 'email': body.email, 'email_norm': email_norm,
                              'password_hash': pw_hash, 'state': 'active',
                              'created_at': timestamp, 'updated_at': timestamp})
        staff_event(db, ctx, 'create_clinician', body.clinician_id, 'success',
                    {'email': body.email, 'clinic_id': clinic_id})
        return {'clinician_id': body.clinician_id, 'first_name': body.first_name, 'last_name': body.last_name,
                'clinic_id': clinic_id, 'contact_email': body.email, 'specialties': specialties, 'state': 'active'}

    @app.patch('/api/v1/clinicians/{clinician_id}')
    def update_clinician(clinician_id: str, body: UpdateClinician, request: Request, user=Depends(current_user)):
        """Edición de médico por el administrador, sincronizada en clinicians/users/logins y registrada en auditoría."""
        ctx = staff_access(request, user, 'user:manage')
        db, timestamp = request.app.state.db, now_string()
        existing = db.clinicians.find_one({'client_id': ctx.client_id, 'clinician_id': clinician_id,
                                           'state': {'$ne': 'deleted'}})
        if not existing:
            fail('CLINICIAN_NOT_FOUND', 404)
        user_doc = db.users.find_one({'client_id': ctx.client_id, 'subject.kind': 'clinician',
                                      'subject.id': clinician_id})
        new_email = body.contact_email
        if new_email:
            email_norm = new_email.casefold()
            own_uid = user_doc['_id'] if user_doc else None
            conflict_u = db.users.find_one({'email_norm': email_norm, '_id': {'$ne': own_uid}})
            conflict_l = db.logins.find_one({'email_norm': email_norm, 'user_id': {'$ne': own_uid}})
            if conflict_u or conflict_l:
                fail('EMAIL_ALREADY_EXISTS', 409)
        new_contact = dict(existing.get('contact') or {})
        if new_email is not None:
            new_contact['email'] = new_email
        elif 'email' in new_contact:
            new_contact['email'] = ''
        specialties = [body.specialty] if body.specialty else []
        updated = db.clinicians.find_one_and_update(
            {'_id': existing['_id'], 'client_id': ctx.client_id},
            {'$set': {'first_name': body.first_name, 'last_name': body.last_name,
                      'contact': new_contact, 'specialties': specialties, 'updated_at': timestamp}},
            return_document=ReturnDocument.AFTER)
        if user_doc:
            u_set = {'first_name': body.first_name, 'last_name': body.last_name, 'updated_at': timestamp}
            if new_email:
                u_set['email'] = new_email
                u_set['email_norm'] = new_email.casefold()
            db.users.update_one({'_id': user_doc['_id']}, {'$set': u_set})
            if new_email:
                db.logins.update_many({'client_id': ctx.client_id, 'user_id': user_doc['_id']},
                                      {'$set': {'email': new_email, 'email_norm': new_email.casefold(),
                                                'updated_at': timestamp}})
        staff_event(db, ctx, 'edit_clinician', clinician_id, 'success',
                    {'first_name': body.first_name, 'last_name': body.last_name,
                     'contact_email': new_email, 'specialty': body.specialty})
        return {'clinician_id': updated['clinician_id'], 'first_name': updated['first_name'],
                'last_name': updated['last_name'], 'clinic_id': updated.get('clinic_id'),
                'contact_email': (updated.get('contact') or {}).get('email') or None,
                'specialties': updated.get('specialties', []), 'state': updated.get('state', 'active')}

    @app.patch('/api/v1/clinicians/{clinician_id}/block')
    def block_clinician(clinician_id: str, body: BlockPatient, request: Request, user=Depends(current_user)):
        """Bloquea o desbloquea un médico en clinicians, users y logins, con auditoría."""
        ctx = staff_access(request, user, 'user:manage')
        db, timestamp = request.app.state.db, now_string()
        existing = db.clinicians.find_one({'client_id': ctx.client_id, 'clinician_id': clinician_id,
                                           'state': {'$ne': 'deleted'}})
        if not existing:
            fail('CLINICIAN_NOT_FOUND', 404)
        next_state = 'blocked' if body.blocked else 'active'
        db.clinicians.update_one({'_id': existing['_id'], 'client_id': ctx.client_id},
                                 {'$set': {'state': next_state, 'updated_at': timestamp}})
        user_docs = list(db.users.find({'client_id': ctx.client_id, 'subject.kind': 'clinician',
                                        'subject.id': clinician_id}))
        db.users.update_many({'client_id': ctx.client_id, 'subject.kind': 'clinician', 'subject.id': clinician_id},
                             {'$set': {'state': next_state, 'updated_at': timestamp}})
        for ud in user_docs:
            db.logins.update_many({'client_id': ctx.client_id, 'user_id': ud['_id']},
                                  {'$set': {'state': next_state, 'updated_at': timestamp}})
        staff_event(db, ctx, 'block_clinician' if body.blocked else 'unblock_clinician',
                    clinician_id, 'success', {'state': next_state})
        return {'clinician_id': clinician_id, 'state': next_state}

    @app.delete('/api/v1/clinicians/{clinician_id}')
    def soft_delete_clinician(clinician_id: str, request: Request, user=Depends(current_user)):
        """Eliminación lógica (soft-delete) de médico: oculta del frontend pero conserva el registro en MongoDB."""
        ctx = staff_access(request, user, 'user:manage')
        db, timestamp = request.app.state.db, now_string()
        existing = db.clinicians.find_one({'client_id': ctx.client_id, 'clinician_id': clinician_id,
                                           'state': {'$ne': 'deleted'}})
        if not existing:
            fail('CLINICIAN_NOT_FOUND', 404)
        db.clinicians.update_one({'_id': existing['_id'], 'client_id': ctx.client_id},
                                 {'$set': {'state': 'deleted', 'deleted_at': timestamp,
                                           'deleted_by': ctx.actor_id, 'updated_at': timestamp}})
        user_docs = list(db.users.find({'client_id': ctx.client_id, 'subject.kind': 'clinician',
                                        'subject.id': clinician_id}))
        db.users.update_many({'client_id': ctx.client_id, 'subject.kind': 'clinician', 'subject.id': clinician_id},
                             {'$set': {'state': 'deleted', 'deleted_at': timestamp,
                                       'deleted_by': ctx.actor_id, 'updated_at': timestamp}})
        for ud in user_docs:
            db.logins.update_many({'client_id': ctx.client_id, 'user_id': ud['_id']},
                                  {'$set': {'state': 'deleted', 'updated_at': timestamp}})
        staff_event(db, ctx, 'delete_clinician', clinician_id, 'success', {'soft_delete': True})
        return {'clinician_id': clinician_id, 'state': 'deleted', 'soft_deleted': True}

    @app.get('/api/v1/operators')
    def list_operators(request: Request, user=Depends(current_user)):
        """Operadores no eliminados del client_id del token, para gestión del administrador."""
        ctx = staff_access(request, user, 'user:manage')
        found = request.app.state.db.users.find(
            {'client_id': ctx.client_id, 'roles': 'operator', 'state': {'$ne': 'deleted'}}
        ).sort([('last_name', 1), ('first_name', 1)]).limit(200)
        return {'results': [{'operator_id': (u.get('subject') or {}).get('id', u['_id']),
                             'user_id': u['_id'], 'first_name': u.get('first_name', ''),
                             'last_name': u.get('last_name', ''), 'email': u.get('email', ''),
                             'state': u.get('state', 'active'), 'created_at': u.get('created_at')}
                            for u in found]}

    @app.post('/api/v1/operators', status_code=201)
    def create_operator(body: CreateOperator, request: Request, user=Depends(current_user)):
        """Alta de operador por el administrador: guarda en users y logins, con auditoría."""
        ctx = staff_access(request, user, 'user:manage')
        db, timestamp = request.app.state.db, now_string()
        email_norm = body.email.casefold()
        if db.users.find_one({'email_norm': email_norm}) or db.logins.find_one({'email_norm': email_norm}):
            staff_event(db, ctx, 'create_operator', body.operator_id, 'conflict')
            fail('EMAIL_ALREADY_EXISTS', 409)
        pw_hash = hash_password(body.password)
        user_id = 'user_operator_' + uuid4().hex
        db.users.insert_one({'_id': user_id, 'client_id': ctx.client_id, 'email': body.email,
                             'email_norm': email_norm, 'password_hash': pw_hash, 'roles': ['operator'],
                             'state': 'active', 'first_name': body.first_name, 'last_name': body.last_name,
                             'subject': {'kind': 'operator', 'id': body.operator_id},
                             'created_at': timestamp, 'updated_at': timestamp})
        db.logins.insert_one({'_id': 'login_' + uuid4().hex, 'client_id': ctx.client_id, 'user_id': user_id,
                              'role': 'operator', 'email': body.email, 'email_norm': email_norm,
                              'password_hash': pw_hash, 'state': 'active',
                              'created_at': timestamp, 'updated_at': timestamp})
        staff_event(db, ctx, 'create_operator', body.operator_id, 'success', {'email': body.email})
        return {'operator_id': body.operator_id, 'first_name': body.first_name, 'last_name': body.last_name,
                'email': body.email, 'role': 'operator', 'state': 'active'}

    @app.patch('/api/v1/operators/{operator_id}')
    def update_operator(operator_id: str, body: UpdateOperator, request: Request, user=Depends(current_user)):
        """Edición de operador por el administrador, sincronizada en users/logins y registrada en auditoría."""
        ctx = staff_access(request, user, 'user:manage')
        db, timestamp = request.app.state.db, now_string()
        existing = db.users.find_one({'client_id': ctx.client_id, 'roles': 'operator',
                                      'subject.id': operator_id, 'state': {'$ne': 'deleted'}})
        if not existing:
            fail('OPERATOR_NOT_FOUND', 404)
        email_norm = body.email.casefold()
        if (db.users.find_one({'email_norm': email_norm, '_id': {'$ne': existing['_id']}}) or
                db.logins.find_one({'email_norm': email_norm, 'user_id': {'$ne': existing['_id']}})):
            fail('EMAIL_ALREADY_EXISTS', 409)
        updated = db.users.find_one_and_update(
            {'_id': existing['_id'], 'client_id': ctx.client_id},
            {'$set': {'first_name': body.first_name, 'last_name': body.last_name,
                      'email': body.email, 'email_norm': email_norm, 'updated_at': timestamp}},
            return_document=ReturnDocument.AFTER)
        db.logins.update_many({'client_id': ctx.client_id, 'user_id': existing['_id']},
                              {'$set': {'email': body.email, 'email_norm': email_norm, 'updated_at': timestamp}})
        staff_event(db, ctx, 'edit_operator', operator_id, 'success',
                    {'first_name': body.first_name, 'last_name': body.last_name, 'email': body.email})
        return {'operator_id': operator_id, 'first_name': updated['first_name'],
                'last_name': updated['last_name'], 'email': updated['email'],
                'state': updated.get('state', 'active')}

    @app.patch('/api/v1/operators/{operator_id}/block')
    def block_operator(operator_id: str, body: BlockPatient, request: Request, user=Depends(current_user)):
        """Bloquea o desbloquea un operador en users y logins, con auditoría."""
        ctx = staff_access(request, user, 'user:manage')
        db, timestamp = request.app.state.db, now_string()
        existing = db.users.find_one({'client_id': ctx.client_id, 'roles': 'operator',
                                      'subject.id': operator_id, 'state': {'$ne': 'deleted'}})
        if not existing:
            fail('OPERATOR_NOT_FOUND', 404)
        next_state = 'blocked' if body.blocked else 'active'
        db.users.update_one({'_id': existing['_id'], 'client_id': ctx.client_id},
                            {'$set': {'state': next_state, 'updated_at': timestamp}})
        db.logins.update_many({'client_id': ctx.client_id, 'user_id': existing['_id']},
                              {'$set': {'state': next_state, 'updated_at': timestamp}})
        staff_event(db, ctx, 'block_operator' if body.blocked else 'unblock_operator',
                    operator_id, 'success', {'state': next_state})
        return {'operator_id': operator_id, 'state': next_state}

    @app.delete('/api/v1/operators/{operator_id}')
    def soft_delete_operator(operator_id: str, request: Request, user=Depends(current_user)):
        """Eliminación lógica (soft-delete) de operador: oculta del frontend pero conserva el registro en MongoDB."""
        ctx = staff_access(request, user, 'user:manage')
        db, timestamp = request.app.state.db, now_string()
        existing = db.users.find_one({'client_id': ctx.client_id, 'roles': 'operator',
                                      'subject.id': operator_id, 'state': {'$ne': 'deleted'}})
        if not existing:
            fail('OPERATOR_NOT_FOUND', 404)
        db.users.update_one({'_id': existing['_id'], 'client_id': ctx.client_id},
                            {'$set': {'state': 'deleted', 'deleted_at': timestamp,
                                      'deleted_by': ctx.actor_id, 'updated_at': timestamp}})
        db.logins.update_many({'client_id': ctx.client_id, 'user_id': existing['_id']},
                              {'$set': {'state': 'deleted', 'updated_at': timestamp}})
        staff_event(db, ctx, 'delete_operator', operator_id, 'success', {'soft_delete': True})
        return {'operator_id': operator_id, 'state': 'deleted', 'soft_deleted': True}

    @app.get('/api/v1/care-team-links')
    def list_links(request: Request, user=Depends(current_user),
                   patient_id: str | None = Query(default=None, pattern=r'^[A-Za-z0-9_-]{1,80}$'),
                   clinician_id: str | None = Query(default=None, pattern=r'^[A-Za-z0-9_-]{1,80}$')):
        ctx = staff_access(request, user, 'care_team:read')
        if set(request.query_params) - {'patient_id', 'clinician_id'}:
            fail('INVALID_INPUT', 422)
        query = {'client_id': ctx.client_id}
        if patient_id:
            query['patient_id'] = patient_id
        if clinician_id:
            query['clinician_id'] = clinician_id
        found = request.app.state.db.care_team_links.find(query).sort('created_at', -1).limit(200)
        return {'results': [public_link(link) for link in found]}

    FILE_KINDS = {'application/pdf': 'pdf', 'image/png': 'image', 'image/jpeg': 'image', 'video/mp4': 'video'}

    @app.post('/api/v1/patients/{patient_id}/exam-documents', status_code=201)
    async def upload_patient_document(patient_id: str, request: Request, user=Depends(current_user),
                                      idempotency_key: str | None = Header(default=None),
                                      x_file_name: str | None = Header(default=None),
                                      x_exam_origin: str | None = Header(default=None),
                                      x_origin_center: str | None = Header(default=None),
                                      x_document_type: str | None = Header(default=None)):
        """Carga de examen por profesional u operador, con origen (contrato, sección 4).

        La carga del propio paciente sigue en POST /api/v1/exam-documents, sin cambios.
        """
        ctx = staff_access(request, user, 'exam:create_internal', 'exam:create_external',
                           'exam:create_external_assigned')
        db = request.app.state.db
        if request.query_params or any(h in request.headers for h in ('x-client-id', 'x-patient-id', 'x-clinician-id')):
            fail('INVALID_INPUT', 422)
        # Regla explícita del contrato: operador marcando 'internal' -> 403, nunca el 422 genérico.
        if x_exam_origin == 'internal' and 'exam:create_internal' not in ctx.permissions:
            staff_event(db, ctx, 'upload_document', patient_id, 'denied')
            fail('ORIGIN_NOT_ALLOWED', 403)
        key = require_key(idempotency_key)
        try:
            meta = CreateExamDocumentV2(
                patient_id=patient_id, origin=x_exam_origin,
                origin_center=unquote(x_origin_center) if x_origin_center else None,
                file_kind=FILE_KINDS.get(request.headers.get('content-type', ''), 'unsupported'),
                **({'document_type': x_document_type} if x_document_type else {}))
        except ValidationError:
            fail('INVALID_INPUT', 422)
        if meta.origin == 'external' and not ctx.permissions & {'exam:create_external', 'exam:create_external_assigned'}:
            fail('ORIGIN_NOT_ALLOWED', 403)
        # Operador: cualquier paciente del tenant. Clínico: solo con vínculo. Si no, 404 unificado.
        patient = visible_patient(db, ctx, meta.patient_id, user['subject']['id'])
        data = bytearray()
        async for chunk in request.stream():
            if len(data) + len(chunk) > MAX_FILE_BYTES:
                fail('FILE_TOO_LARGE', 413)
            data.extend(chunk)
        content = bytes(data)
        try:
            filename, media_type = validate_document(x_file_name, request.headers.get('content-type', ''), content)
        except ValueError as error:
            fail(str(error), 422)
        digest = fingerprint({'filename': filename, 'sha256': sha256(content).hexdigest(),
                              **meta.model_dump()})
        lookup = {'client_id': ctx.client_id, 'created_by': ctx.actor_id, 'creation_key': key}
        def replay(existing):
            if existing['creation_hash'] != digest:
                fail('IDEMPOTENCY_CONFLICT', 409)
            return public_document(existing)
        existing = db.exam_documents.find_one(lookup)
        if existing:
            return replay(existing)
        identifier, timestamp = uuid4().hex, now_string()
        event = {'actor_id': ctx.actor_id, 'action': 'upload_document', 'occurred_at': timestamp,
                 'origin': ctx.origin, 'result': 'success', 'target_id': identifier,
                 'exam_origin': meta.origin, 'actor_role': ctx.role}
        document = {'_id': identifier, 'document_id': identifier, 'client_id': ctx.client_id,
                    'patient_id': patient['patient_id'],
                    'clinician_ids': linked_clinicians(db, ctx.client_id, patient['patient_id']),
                    'filename': filename, 'content_type': media_type, 'size_bytes': len(content),
                    'content': content, 'status': 'received', 'revision': 1, 'updated_at': timestamp,
                    'review_reason': '', 'created_at': timestamp, 'created_by': ctx.actor_id,
                    'created_by_role': ctx.role, 'origin': meta.origin, 'origin_center': meta.origin_center,
                    'file_kind': meta.file_kind, 'document_type': meta.document_type,
                    'creation_key': key, 'creation_hash': digest, 'audit': [event]}
        try:
            db.exam_documents.insert_one(document)
        except DuplicateKeyError:
            return replay(db.exam_documents.find_one(lookup))
        staff_event(db, ctx, 'upload_document', identifier, 'success',
                    {'patient_id': patient_id, 'filename': filename, 'actor_role': ctx.role})
        return public_document(document)

    def order_access(request: Request, user, *any_permission):
        role = user['roles'][0]
        order_perms = ORDER_PERMISSIONS.get(role, frozenset())
        ctx = Context(actor_id=user['_id'], client_id=user['client_id'], role=role,
                      permissions=PERMISSIONS.get(role, frozenset()) | order_perms,
                      patient_ids=frozenset(), origin=request.client.host, features=frozenset())
        if not (order_perms & set(any_permission)):
            staff_event(request.app.state.db, ctx, 'order_access', '', 'denied')
            fail('FORBIDDEN', 403)
        return ctx

    def public_order(o):
        return {
            'order_id': o.get('order_id', o['_id']),
            'patient_id': o['patient_id'],
            'patient_name': o.get('patient_name', o['patient_id']),
            'clinician_id': o['clinician_id'],
            'clinician_name': o.get('clinician_name', o['clinician_id']),
            'exam_name': o.get('exam_name', ''),
            'document_type': o.get('document_type', 'clinical_document'),
            'notes': o.get('notes', ''),
            'status': o.get('status', 'pending'),
            'origin': o.get('origin'),
            'origin_center': o.get('origin_center'),
            'document_id': o.get('document_id'),
            'filename': o.get('filename'),
            'uploaded_by_role': o.get('uploaded_by_role'),
            'uploaded_at': o.get('uploaded_at'),
            'history': o.get('history', []),
            'created_at': o.get('created_at'),
            'updated_at': o.get('updated_at'),
        }

    @app.post('/api/v1/exam-orders', status_code=201)
    def create_exam_order(body: CreateExamOrder, request: Request, user=Depends(current_user)):
        """Médico solicita un examen para uno de sus pacientes vinculados (nace en estado pending)."""
        ctx = order_access(request, user, 'order:create')
        db, timestamp = request.app.state.db, now_string()
        clinician_id = user['subject']['id']
        patient = visible_patient(db, ctx, body.patient_id, clinician_id)
        patient_name = f"{patient.get('first_name', '')} {patient.get('last_name', '')}".strip() or body.patient_id
        clinician_name = f"{user.get('first_name', '')} {user.get('last_name', '')}".strip() or clinician_id
        order_id = 'ord_' + uuid4().hex[:12]
        order = {
            '_id': order_id, 'order_id': order_id, 'client_id': ctx.client_id,
            'patient_id': patient['patient_id'], 'patient_name': patient_name,
            'clinician_id': clinician_id, 'clinician_name': clinician_name,
            'exam_name': body.exam_name.strip(), 'document_type': body.document_type,
            'notes': body.notes.strip(), 'status': 'pending',
            'origin': None, 'origin_center': None,
            'document_id': None, 'filename': None, 'uploaded_by_role': None, 'uploaded_at': None,
            'history': [{'status': 'pending', 'actor_id': ctx.actor_id, 'actor_role': ctx.role,
                         'note': body.notes.strip(), 'occurred_at': timestamp}],
            'created_at': timestamp, 'updated_at': timestamp,
        }
        db.exam_orders.insert_one(order)
        staff_event(db, ctx, 'create_exam_order', order_id, 'success',
                    {'patient_id': patient['patient_id'], 'exam_name': order['exam_name']})
        return public_order(order)

    @app.get('/api/v1/exam-orders')
    def list_exam_orders(request: Request, user=Depends(current_user)):
        """Lista órdenes de exámenes según el rol (paciente: propias, médico: asignados, operador/admin: clínica)."""
        ctx = order_access(request, user, 'order:read_own', 'order:read_assigned', 'order:read_all')
        db = request.app.state.db
        query = {'client_id': ctx.client_id}
        if ctx.role == 'patient':
            query['patient_id'] = user['subject']['id']
        elif ctx.role == 'clinician':
            clinician_id = user['subject']['id']
            linked_ids = [l['patient_id'] for l in db.care_team_links.find(
                {'client_id': ctx.client_id, 'clinician_id': clinician_id, 'state': 'active'})]
            query['$or'] = [{'clinician_id': clinician_id}, {'patient_id': {'$in': linked_ids}}]
        found = db.exam_orders.find(query).sort('created_at', -1).limit(200)
        return {'results': [public_order(o) for o in found]}

    @app.post('/api/v1/exam-orders/{order_id}/upload')
    async def upload_exam_order_file(order_id: str, request: Request, user=Depends(current_user),
                                     x_file_name: str | None = Header(default=None),
                                     x_origin_center: str | None = Header(default=None),
                                     x_exam_origin: str | None = Header(default=None)):
        """Paciente (centro externo) u Operador adjunta el archivo correspondiente a una orden de examen."""
        ctx = order_access(request, user, 'order:upload_own', 'order:upload')
        db = request.app.state.db
        order = db.exam_orders.find_one({'client_id': ctx.client_id, 'order_id': order_id})
        if not order:
            fail('NOT_FOUND', 404)
        if ctx.role == 'patient' and order['patient_id'] != user['subject']['id']:
            fail('NOT_FOUND', 404)
        data = bytearray()
        async for chunk in request.stream():
            if len(data) + len(chunk) > MAX_FILE_BYTES:
                fail('FILE_TOO_LARGE', 413)
            data.extend(chunk)
        content = bytes(data)
        try:
            filename, media_type = validate_document(x_file_name, request.headers.get('content-type', ''), content)
        except ValueError as error:
            fail(str(error), 422)
        if order.get('document_type') == 'xray_image' and media_type not in ('image/png', 'image/jpeg'):
            fail('XRAY_IMAGE_REQUIRED', 422)
        origin_center = unquote(x_origin_center).strip() if x_origin_center else None
        if ctx.role == 'patient':
            origin = 'external'
            if not origin_center or len(origin_center) < 2:
                fail('CENTER_REQUIRED', 422)
        else:
            origin = 'internal' if (x_exam_origin == 'internal' and not origin_center) else 'external'
            if origin == 'external' and (not origin_center or len(origin_center) < 2):
                origin = 'internal'
                origin_center = None
        timestamp = now_string()
        doc_id = uuid4().hex
        file_kind = FILE_KINDS.get(media_type, 'pdf')
        doc_event = {'actor_id': ctx.actor_id, 'action': 'upload_order_document', 'occurred_at': timestamp,
                     'origin': ctx.origin, 'result': 'success', 'target_id': doc_id,
                     'order_id': order_id, 'exam_origin': origin, 'actor_role': ctx.role}
        document = {'_id': doc_id, 'document_id': doc_id, 'client_id': ctx.client_id,
                    'patient_id': order['patient_id'], 'order_id': order_id,
                    'clinician_ids': linked_clinicians(db, ctx.client_id, order['patient_id']),
                    'filename': filename, 'content_type': media_type, 'size_bytes': len(content),
                    'content': content, 'status': 'received', 'revision': 1, 'updated_at': timestamp,
                    'review_reason': '', 'created_at': timestamp, 'created_by': ctx.actor_id,
                    'created_by_role': ctx.role, 'origin': origin, 'origin_center': origin_center,
                    'file_kind': file_kind, 'document_type': order.get('document_type', 'clinical_document'),
                    'creation_key': f'order:{order_id}:{doc_id}',
                    'creation_hash': fingerprint({'order_id': order_id, 'sha256': sha256(content).hexdigest()}),
                    'audit': [doc_event]}
        db.exam_documents.insert_one(document)
        hist_entry = {'status': order.get('status', 'pending'), 'actor_id': ctx.actor_id, 'actor_role': ctx.role,
                      'note': f'Archivo cargado: {filename}' + (f' ({origin_center})' if origin_center else ''),
                      'occurred_at': timestamp}
        updated = db.exam_orders.find_one_and_update(
            {'_id': order['_id'], 'client_id': ctx.client_id},
            {'$set': {'document_id': doc_id, 'filename': filename, 'origin': origin,
                      'origin_center': origin_center, 'uploaded_by_role': ctx.role,
                      'uploaded_at': timestamp, 'updated_at': timestamp},
             '$push': {'history': hist_entry}},
            return_document=ReturnDocument.AFTER)
        staff_event(db, ctx, 'upload_exam_order_file', order_id, 'success',
                    {'patient_id': order['patient_id'], 'document_id': doc_id, 'filename': filename,
                     'origin': origin, 'origin_center': origin_center})
        return public_order(updated)

    @app.patch('/api/v1/exam-orders/{order_id}/status')
    def update_exam_order_status(order_id: str, body: UpdateExamOrderStatus, request: Request,
                                 user=Depends(current_user)):
        """Operador actualiza el estado de una orden de examen: pending -> confirmed -> validated."""
        ctx = order_access(request, user, 'order:update_status')
        db, timestamp = request.app.state.db, now_string()
        order = db.exam_orders.find_one({'client_id': ctx.client_id, 'order_id': order_id})
        if not order:
            fail('NOT_FOUND', 404)
        allowed = {'pending': {'confirmed'}, 'confirmed': {'validated'}}
        current_status = order.get('status', 'pending')
        if body.status not in allowed.get(current_status, set()):
            fail('INVALID_TRANSITION', 409)
        if body.status == 'validated' and not order.get('document_id'):
            fail('FILE_REQUIRED_TO_VALIDATE', 422)
        hist_entry = {'status': body.status, 'actor_id': ctx.actor_id, 'actor_role': ctx.role,
                      'note': body.note.strip(), 'occurred_at': timestamp}
        updated = db.exam_orders.find_one_and_update(
            {'_id': order['_id'], 'client_id': ctx.client_id},
            {'$set': {'status': body.status, 'updated_at': timestamp},
             '$push': {'history': hist_entry}},
            return_document=ReturnDocument.AFTER)
        if order.get('document_id'):
            doc_evt = {'actor_id': ctx.actor_id, 'action': 'order_status_' + body.status,
                       'occurred_at': timestamp, 'origin': ctx.origin, 'result': 'success',
                       'target_id': order['document_id'], 'to_status': body.status}
            db.exam_documents.update_one(
                {'client_id': ctx.client_id, 'document_id': order['document_id']},
                {'$set': {'status': body.status, 'updated_at': timestamp}, '$push': {'audit': doc_evt}})
        staff_event(db, ctx, 'update_exam_order_status', order_id, 'success',
                    {'patient_id': order['patient_id'], 'from_status': current_status, 'to_status': body.status})
        return public_order(updated)

    @app.get('/api/v1/exam-orders/{order_id}/file')
    def read_exam_order_file(order_id: str, request: Request, user=Depends(current_user)):
        """Permite al operador, médico vinculado o paciente propietario visualizar el archivo adjunto a una orden."""
        ctx = order_access(request, user, 'order:read_all', 'order:read_assigned', 'order:read_own')
        db = request.app.state.db
        order = db.exam_orders.find_one({'client_id': ctx.client_id, 'order_id': order_id})
        if not order or not order.get('document_id'):
            fail('NOT_FOUND', 404)
        if ctx.role == 'patient' and order['patient_id'] != user['subject']['id']:
            fail('NOT_FOUND', 404)
        if ctx.role == 'clinician':
            visible_patient(db, ctx, order['patient_id'], user['subject']['id'])
        doc = db.exam_documents.find_one({'client_id': ctx.client_id, 'document_id': order['document_id']})
        if not doc:
            fail('NOT_FOUND', 404)
        staff_event(db, ctx, 'view_exam_order_file', order_id, 'success',
                    {'patient_id': order['patient_id'], 'document_id': doc['document_id'], 'filename': doc['filename']})
        return Response(doc['content'], media_type=doc['content_type'], headers={
            'Content-Disposition': f'inline; filename="{doc["filename"]}"',
            'X-Document-Filename': quote(doc['filename']),
        })

    @app.get('/api/v1/demo/range-example')
    def range_example(request: Request, user=Depends(current_user)):
        access(request, user, 'exam:read')
        return Response(synthetic_pdf(), media_type='application/pdf', headers={
            'Content-Disposition': 'attachment; filename="evaluacion-kinesiologica-FICTICIA.pdf"'})

    @app.post('/api/v1/exam-documents/{identifier}/range-review')
    def range_review(identifier: str, request: Request, user=Depends(current_user)):
        ctx = access(request, user, 'exam:validate')
        if request.query_params or any(request.headers.get(h) for h in ('X-Client-Id', 'X-Patient-Id', 'X-Clinician-Id')):
            fail('INVALID_INPUT', 422)
        db = request.app.state.db
        scope = {**document_scope(ctx, user), 'document_id': identifier}
        doc = db.exam_documents.find_one(scope)
        if not doc:
            fail('NOT_FOUND', 404)
        result = read_ranges(doc['content'], doc['content_type'])
        event = {'actor_id': ctx.actor_id, 'action': 'document_range_review', 'occurred_at': now_string(),
                 'origin': ctx.origin, 'result': result['outcome'], 'target_id': identifier,
                 'algorithm_version': result['version']}
        # Immutable uploaded bytes; automatic reading does not validate or change the review revision.
        db.exam_documents.update_one(scope, {'$set': {'range_review': result}, '$push': {'audit': event}})
        return result

    @app.get('/api/v1/exam-documents/{identifier}/file')
    def document_file(identifier: str, request: Request, user=Depends(current_user)):
        ctx = access(request, user, 'exam:read')
        doc = request.app.state.db.exam_documents.find_one({**document_scope(ctx, user), 'document_id': identifier})
        if not doc:
            fail('NOT_FOUND', 404)
        return Response(doc['content'], media_type=doc['content_type'], headers={
            'Content-Disposition': "attachment; filename*=UTF-8''" + quote(doc['filename'], safe=''),
            'Cache-Control': 'no-store', 'X-Content-Type-Options': 'nosniff'})

    @app.post('/api/v1/demo/clinical-tests', status_code=201)
    def create(body: CreateExam, request: Request, user=Depends(current_user), idempotency_key: str | None = Header(default=None)):
        """Legacy structured synthetic fixture; disabled in the evaluation app."""
        if not settings.structured_demo_enabled:
            fail("STRUCTURED_DEMO_DISABLED", 403)
        ctx = access(request, user, 'exam:create')
        key, db = require_key(idempotency_key), request.app.state.db
        if body.patient_id not in ctx.patient_ids or not db.cases.find_one({
            'client_id': ctx.client_id, 'case_id': body.case_id, 'patient_id': body.patient_id}):
            fail('NOT_FOUND', 404)
        digest = fingerprint(body.model_dump())
        lookup = {'client_id': ctx.client_id, 'created_by': ctx.actor_id, 'creation_key': key}
        def replay(existing):
            if not existing or existing['creation_hash'] != digest:
                fail('IDEMPOTENCY_CONFLICT', 409)
            return public(existing)
        existing = db.clinical_tests.find_one(lookup)
        if existing:
            return replay(existing)
        now, identifier = now_string(), 'ct_' + uuid4().hex
        ex = {**lookup, 'clinical_test_id': identifier, 'extraction_id': 'cte_' + uuid4().hex,
              'patient_id': body.patient_id, 'case_id': body.case_id, 'title': body.title,
              'document_type': body.document_type, 'schema_version': 'demo-0.2', 'synthetic_only': True,
              'identity_match': body.identity_match, 'proposal': [asdict(Marker(**m.model_dump())) for m in body.markers],
              'confirmed': [], 'status': 'awaiting_confirmation', 'revision': 1, 'confirmed_by': None,
              'confirmed_at': None, 'validated_by': None, 'validated_at': None, 'reviews': [],
              'created_at': now, 'updated_at': now, 'creation_hash': digest,
              'receipts': [], 'edits': [], 'review_policy': POLICY, 'score_status': 'not_confirmed',
              'audit': [{'actor_id': ctx.actor_id, 'client_id': ctx.client_id, 'action': 'create_synthetic',
                         'occurred_at': now, 'origin': ctx.origin, 'result': 'success', 'revision': 1}]}
        try:
            db.clinical_tests.insert_one(ex)
        except DuplicateKeyError:
            return replay(db.clinical_tests.find_one(lookup))
        return public(ex)

    @app.get('/api/v1/clinical-tests')
    def exams(request: Request, user=Depends(current_user)):
        ctx = access(request, user, 'exam:read')
        query = {'client_id': ctx.client_id, 'patient_id': {'$in': list(ctx.patient_ids)}}
        if ctx.role == 'clinician':
            query['status'] = {'$in': ['confirmed', 'clinically_validated', 'rejected']}
        return [public(ex) for ex in request.app.state.db.clinical_tests.find(query).sort('created_at', -1).limit(100)]

    @app.get('/api/v1/clinical-tests/{identifier}/extraction')
    def detail(identifier: str, request: Request, user=Depends(current_user)):
        ctx = access(request, user, 'exam:read')
        ex = scoped_exam(request.app.state.db, ctx, identifier)
        if ctx.role == 'clinician' and ex['status'] in {'awaiting_confirmation', 'discarded'}:
            fail('NOT_FOUND', 404)
        return public(ex)

    @app.patch('/api/v1/clinical-tests/{identifier}/extraction')
    def action(identifier: str, body: ActionInput, request: Request, user=Depends(current_user), idempotency_key: str | None = Header(default=None)):
        if user['roles'][0] == 'patient' and not settings.structured_demo_enabled:
            fail('STRUCTURED_DEMO_DISABLED', 403)
        ctx = access(request, user, 'exam:confirm' if body.action in {'confirm', 'discard'} else 'exam:validate')
        key, db = require_key(idempotency_key), request.app.state.db
        ex = scoped_exam(db, ctx, identifier)
        digest, receipt_key = fingerprint(body.model_dump()), f'{ctx.actor_id}:{key}'
        def replay(document):
            for receipt in document['receipts']:
                if receipt['key'] == receipt_key:
                    if receipt['hash'] != digest:
                        fail('IDEMPOTENCY_CONFLICT', 409)
                    return {**receipt['result'], 'replayed': True}
        previous = replay(ex)
        if previous:
            return previous
        if len(ex['receipts']) >= 30:
            fail('DEMO_OPERATION_LIMIT', 409)
        markers, edits = tuple(Marker(**m) for m in ex['proposal']), []
        for correction in body.corrections:
            if correction.marker_code not in {m.marker_code for m in markers}:
                fail('UNKNOWN_MARKER', 422)
            original = next(m.value_canonical for m in markers if m.marker_code == correction.marker_code)
            markers = tuple(replace(m, value_canonical=correction.value_canonical) if m.marker_code == correction.marker_code else m for m in markers)
            edits.append({**correction.model_dump(), 'original_value': original, 'actor_id': ctx.actor_id, 'at': now_string()})
        override = body.identity_confirmed and ex['identity_match'] != 'match'
        if (body.resolved_markers or override) and len(body.review_reason.strip()) < 3:
            fail('REVIEW_REASON_REQUIRED', 422)
        try:
            outcome = transition(to_domain(ex, markers), ctx, body.action, body.extraction_id, body.expected_revision,
                                 datetime.now(timezone.utc), resolved_markers=frozenset(body.resolved_markers),
                                 identity_confirmed=body.identity_confirmed, confidence_threshold=POLICY['confidence_threshold'])
        except RuleError as error:
            code = str(error)
            db.security_events.insert_one({'client_id': ctx.client_id, 'actor_id': ctx.actor_id, 'action': body.action,
                'occurred_at': now_string(), 'origin': ctx.origin, 'result': 'denied', 'code': code, 'clinical_test_id': identifier})
            fail(code, 409 if code in {'REVISION_CONFLICT', 'EXTRACTION_SUPERSEDED', 'INVALID_TRANSITION'} else 422)
        updated = outcome.extraction
        result = {'clinical_test_id': identifier, 'status': updated.status, 'revision': updated.revision}
        event = {**asdict(outcome.event), 'review_policy': POLICY['version'], 'identity_override': override,
                 'resolved_markers': sorted(body.resolved_markers), 'corrected_markers': [c.marker_code for c in body.corrections]}
        review = {'actor_id': ctx.actor_id, 'at': event['occurred_at'], 'reason': body.review_reason,
                  'identity_override': override, 'resolved_markers': sorted(body.resolved_markers)}
        update = {'status': updated.status, 'revision': updated.revision,
                  'confirmed': [asdict(m) for m in updated.confirmed], 'confirmed_by': updated.confirmed_by,
                  'confirmed_at': updated.confirmed_at, 'validated_by': updated.validated_by,
                  'validated_at': updated.validated_at, 'updated_at': now_string(),
                  'score_status': 'catalog_pending' if updated.status in {'confirmed', 'clinically_validated'} else 'excluded'}
        changed = db.clinical_tests.find_one_and_update(
            {'_id': ex['_id'], 'client_id': ctx.client_id, 'revision': body.expected_revision, 'extraction_id': body.extraction_id},
            {'$set': update, '$push': {'audit': event, 'edits': {'$each': edits}, 'reviews': review,
                                      'receipts': {'key': receipt_key, 'hash': digest, 'result': result}}},
            return_document=ReturnDocument.AFTER)
        if not changed:
            previous = replay(scoped_exam(db, ctx, identifier))
            if previous:
                return previous
            fail('REVISION_CONFLICT', 409)
        return result

    @app.get('/api/v1/clinical-tests/{identifier}/eligibility')
    def eligibility(identifier: str, request: Request, user=Depends(current_user)):
        ctx = access(request, user, 'score:read', 'lab_scoring')
        ex = scoped_exam(request.app.state.db, ctx, identifier)
        try:
            result = score_eligibility(to_domain(ex), ctx, canonical_units=UNITS,
                                       scoring_version='not-implemented', catalog_version='synthetic-v1')
        except RuleError as error:
            fail(str(error), 409)
        return {**asdict(result), 'score': None, 'reason': 'CLINICAL_CATALOG_PENDING'}

    static = Path(__file__).parent / 'static'
    app.mount('/static', StaticFiles(directory=static), name='static')
    @app.get('/', include_in_schema=False)
    def index():
        return FileResponse(static / 'index.html')
    return app
