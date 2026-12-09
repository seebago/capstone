import re
from datetime import datetime, timezone
from pymongo import MongoClient, ASCENDING
from pymongo.errors import CollectionInvalid, OperationFailure
from .security import hash_password


def now_string():
    return datetime.now(timezone.utc).isoformat()


def normalize_phone(phone: str) -> str:
    """Normaliza un número telefónico dejando solo '+' inicial (si existe) y dígitos."""
    cleaned = phone.strip()
    plus = '+' if cleaned.startswith('+') else ''
    digits = re.sub(r'\D', '', cleaned)
    return plus + digits


def connect(settings):
    client = MongoClient(settings.mongo_uri, serverSelectionTimeoutMS=3000, tz_aware=True)
    client.admin.command('ping')
    return client


def initialize(db, password):
    """Only seeds synthetic demo DBs; never imports the supplied document's data."""
    collections = ('tenants', 'patients', 'clinics', 'clinicians', 'cases', 'users',
                   'care_team_links', 'clinical_tests', 'security_events', 'exam_documents',
                   'logins', 'invitation_codes', 'exam_orders')
    for name in collections:
        if name not in db.list_collection_names():
            try:
                db.create_collection(name, validator={'$jsonSchema': {
                    'bsonType': 'object', 'required': ['client_id'],
                    'properties': {'client_id': {'bsonType': 'string', 'minLength': 1}}
                }})
            except CollectionInvalid:
                # Otra instancia (arranque en frío concurrente en Vercel) la creó entre
                # list_collection_names() y create_collection(): ya existe, seguir.
                pass
            except OperationFailure as error:
                if error.code != 48:  # NamespaceExists: misma carrera, detectada por el servidor.
                    raise
        db[name].create_index([('client_id', ASCENDING)])
    for collection, field in [('patients', 'patient_id'), ('clinics', 'clinic_id'),
                               ('clinicians', 'clinician_id'), ('cases', 'case_id'),
                               ('users', 'email_norm'), ('clinical_tests', 'clinical_test_id')]:
        db[collection].create_index([('client_id', 1), (field, 1)], unique=True)
    db.users.create_index('email_norm', unique=True)
    db.users.create_index('access_code_digest', unique=True, sparse=True)
    db.clinical_tests.create_index([('client_id', 1), ('patient_id', 1), ('created_at', -1)])
    db.clinical_tests.create_index([('client_id', 1), ('created_by', 1), ('creation_key', 1)], unique=True)
    db.care_team_links.create_index([('client_id', 1), ('clinician_id', 1), ('patient_id', 1)], unique=True)
    db.exam_documents.create_index([('client_id', 1), ('created_by', 1), ('creation_key', 1)], unique=True)
    db.exam_documents.create_index([('client_id', 1), ('patient_id', 1), ('created_at', -1)])
    db.logins.create_index([('client_id', 1), ('user_id', 1)], unique=True)
    db.logins.create_index('email_norm', unique=True, sparse=True)
    db.logins.create_index('phone_norm', unique=True, sparse=True)
    db.invitation_codes.create_index([('client_id', 1), ('phone_norm', 1)])
    db.invitation_codes.create_index([('client_id', 1), ('patient_id', 1)])
    db.invitation_codes.create_index('code', unique=True)
    db.exam_orders.create_index([('client_id', 1), ('patient_id', 1), ('created_at', -1)])
    db.exam_orders.create_index([('client_id', 1), ('clinician_id', 1), ('created_at', -1)])
    db.exam_orders.create_index([('client_id', 1), ('status', 1)])
    now = now_string()
    def insert(collection, identifier, **fields):
        db[collection].update_one({'_id': identifier}, {'$setOnInsert': {'_id': identifier,
                                 'created_at': now, 'updated_at': now, **fields}}, upsert=True)
    demo_phones = {
        'patient_alpha': '+44 20 7946 0001',
        'patient_alpha_unlinked': '+44 20 7946 0002',
        'patient_beta': '+44 20 7946 0003',
    }
    for tenant in ['alpha', 'beta']:
        client_id = f'demo_{tenant}'
        clinic_id = f'clinic_{tenant}'
        clinician_id = f'clinician_{tenant}'
        insert('tenants', client_id, client_id=client_id, name=f'Demo {tenant.title()}',
               features=['clinical_tests', 'lab_scoring'])
        insert('clinics', clinic_id, client_id=client_id, clinic_id=clinic_id,
               name=f'WellQ Demo {tenant.title()}', address='Synthetic location', state='active', metadata={'synthetic': True})
        insert('clinicians', clinician_id, client_id=client_id, clinician_id=clinician_id,
               first_name='Demo', last_name=f'Clinician {tenant.title()}', clinic_id=clinic_id,
               clinic_ids=[clinic_id], contact={'email': f'clinician.{tenant}@wellq.test'},
               specialties=[], state='active', validated=True)
        # Second alpha patient is deliberately unlinked to test within-tenant access.
        for suffix in (['', '_unlinked'] if tenant == 'alpha' else ['']):
            patient_id = f'patient_{tenant}{suffix}'
            phone = demo_phones[patient_id]
            pw_hash = hash_password(password)
            insert('patients', patient_id, client_id=client_id, patient_id=patient_id,
                   first_name='Demo', last_name=f'Patient {tenant.title()}{suffix}',
                   birth_date='1996-05-14',
                   contact={'email': f'patient.{tenant}{suffix}@wellq.test', 'phone': phone},
                   ids={}, metadata={'source': 'capstone_synthetic'}, state='active', status='active')
            insert('cases', f'case_{tenant}{suffix}', client_id=client_id, case_id=f'case_{tenant}{suffix}',
                   patient_id=patient_id, title='Synthetic examination follow-up', status='active',
                   start_date='2026-09-30', diagnosis_codes=[], treatment_goals=[])
            insert('users', f'user_patient_{tenant}{suffix}', client_id=client_id,
                   email=f'patient.{tenant}{suffix}@wellq.test', email_norm=f'patient.{tenant}{suffix}@wellq.test',
                   password_hash=pw_hash, roles=['patient'], state='active',
                   first_name='Demo', last_name='Patient', subject={'kind': 'patient', 'id': patient_id})
            insert('logins', f'login_patient_{tenant}{suffix}', client_id=client_id,
                   user_id=f'user_patient_{tenant}{suffix}', patient_id=patient_id, role='patient',
                   phone=phone, phone_norm=normalize_phone(phone), password_hash=pw_hash,
                   invited=True, registered=True, state='active')
        insert('care_team_links', f'link_{tenant}', client_id=client_id,
               clinic_id=clinic_id, clinician_id=clinician_id, patient_id=f'patient_{tenant}', state='active')
        clin_pw = hash_password(password)
        insert('users', f'user_clinician_{tenant}', client_id=client_id,
               email=f'clinician.{tenant}@wellq.test', email_norm=f'clinician.{tenant}@wellq.test',
               password_hash=clin_pw, roles=['clinician'], state='active',
               first_name='Demo', last_name='Clinician', subject={'kind': 'clinician', 'id': clinician_id})
        insert('logins', f'login_clinician_{tenant}', client_id=client_id,
               user_id=f'user_clinician_{tenant}', role='clinician',
               email=f'clinician.{tenant}@wellq.test', email_norm=f'clinician.{tenant}@wellq.test',
               password_hash=clin_pw, state='active')
        # Roles del contrato de pacientes/asignación: un admin y un operador sintéticos por tenant.
        for role in ('admin', 'operator'):
            staff_pw = hash_password(password)
            staff_email = f'{role}.{tenant}@wellq.test'
            insert('users', f'user_{role}_{tenant}', client_id=client_id,
                   email=staff_email, email_norm=staff_email,
                   password_hash=staff_pw, roles=[role], state='active',
                   first_name='Demo', last_name=role.title(), subject={'kind': role, 'id': f'{role}_{tenant}'})
            insert('logins', f'login_{role}_{tenant}', client_id=client_id,
                   user_id=f'user_{role}_{tenant}', role=role,
                   email=staff_email, email_norm=staff_email,
                   password_hash=staff_pw, state='active')
