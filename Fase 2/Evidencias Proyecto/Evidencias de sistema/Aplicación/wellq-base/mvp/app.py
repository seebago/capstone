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
from .database import connect, initialize, now_string
from .models import (AccessCodeLogin, ActionInput, CreateCareTeamLink, CreateExam, CreateExamDocumentV2,
                     CreatePatient, Login, DemoProfile, DocumentReview)
from pydantic import ValidationError
from .security import PERMISSIONS, check_password, hash_password, subject_from_token, token_for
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
        ctx = context_for(request.app.state.db, user, request)
        return {'email': user['email'], 'role': ctx.role, 'client_id': ctx.client_id,
                'features': sorted(ctx.features), 'review_policy': POLICY, 'synthetic_only': True}

    @app.get('/api/patients')
    def patients(request: Request, user=Depends(current_user)):
        ctx = access(request, user, 'exam:read')
        db = request.app.state.db
        return [{'patient_id': p['patient_id'], 'first_name': p['first_name'], 'last_name': p['last_name'],
                 'cases': list(db.cases.find({'client_id': ctx.client_id, 'patient_id': p['patient_id']}, {'_id': 0}))}
                for p in db.patients.find({'client_id': ctx.client_id, 'patient_id': {'$in': list(ctx.patient_ids)}})]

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

    def staff_event(db, ctx, action, target_id, result='success'):
        # Auditoría de cinco dimensiones: quién, qué, cuándo, desde dónde, resultado.
        db.security_events.insert_one({'client_id': ctx.client_id, 'actor_id': ctx.actor_id,
            'action': action, 'occurred_at': now_string(), 'origin': ctx.origin,
            'result': result, 'target_id': target_id})

    def linked_clinicians(db, client_id, patient_id):
        return sorted(r['clinician_id'] for r in db.care_team_links.find(
            {'client_id': client_id, 'patient_id': patient_id, 'state': 'active'}, {'clinician_id': 1}))

    def public_patient(db, p):
        return {'patient_id': p['patient_id'], 'first_name': p['first_name'], 'last_name': p['last_name'],
                'document_id': p.get('ids', {}).get('document_id'), 'birth_date': p.get('birth_date'),
                'contact_email': p.get('contact', {}).get('email') or None, 'state': p.get('state', 'active'),
                'linked_clinician_ids': linked_clinicians(db, p['client_id'], p['patient_id'])}

    @app.post('/api/v1/patients', status_code=201)
    def create_patient(body: CreatePatient, request: Request, user=Depends(current_user)):
        ctx = staff_access(request, user, 'patient:create')
        db, timestamp = request.app.state.db, now_string()
        patient = {'_id': uuid4().hex, 'client_id': ctx.client_id, 'patient_id': body.patient_id,
                   'first_name': body.first_name, 'last_name': body.last_name,
                   'contact': {'email': body.contact_email or '', 'phone': ''},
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
        staff_event(db, ctx, 'create_patient', body.patient_id)
        return public_patient(db, patient)

    @app.get('/api/v1/patients')
    def search_patients(request: Request, user=Depends(current_user),
                        query: str = Query(default='', max_length=80)):
        # Distinta de GET /api/patients (clínico, filtrada por vínculo), que no se modifica.
        ctx = staff_access(request, user, 'patient:search', 'patient:read')
        if set(request.query_params) - {'query'}:
            fail('INVALID_INPUT', 422)  # p. ej. ?client_id=: el tenant nunca viene del cliente
        db = request.app.state.db
        filters = [{'client_id': ctx.client_id}]
        for word in query.split():
            pattern = {'$regex': re.escape(word), '$options': 'i'}
            filters.append({'$or': [{'first_name': pattern}, {'last_name': pattern},
                                    {'ids.document_id': pattern}, {'patient_id': pattern}]})
        found = db.patients.find({'$and': filters}).sort([('last_name', 1), ('first_name', 1)]).limit(50)
        return {'results': [{'patient_id': p['patient_id'], 'first_name': p['first_name'],
                             'last_name': p['last_name'],
                             'linked_clinician_ids': linked_clinicians(db, ctx.client_id, p['patient_id'])}
                            for p in found]}

    def visible_patient(db, ctx, patient_id, subject_id):
        """Paciente del tenant del token que este rol puede ver, o 404 PATIENT_NOT_FOUND.

        Mismo 404 si no existe, si es de otro client_id o si el clínico no tiene
        vínculo activo: no se revela la existencia del paciente.
        """
        patient = db.patients.find_one({'client_id': ctx.client_id, 'patient_id': patient_id})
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
        """Clínicos activos del client_id del token, para el selector de asignación del admin."""
        ctx = staff_access(request, user, 'care_team:assign', 'care_team:read')
        if request.query_params:
            fail('INVALID_INPUT', 422)
        found = request.app.state.db.clinicians.find({'client_id': ctx.client_id, 'state': 'active'}).sort(
            [('last_name', 1), ('first_name', 1)]).limit(200)
        return {'results': [{'clinician_id': c['clinician_id'], 'first_name': c.get('first_name', ''),
                             'last_name': c.get('last_name', ''), 'clinic_id': c.get('clinic_id')} for c in found]}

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
        return public_document(document)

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
