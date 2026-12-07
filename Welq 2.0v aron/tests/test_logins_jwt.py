"""Pruebas de colección logins y flujos JWT por rol (paciente 2 pasos, médico, admin, operador)."""
from datetime import datetime, timedelta, timezone
from uuid import uuid4
import pytest
from fastapi.testclient import TestClient
from mvp.app import create_app
from mvp.database import normalize_phone
from mvp.settings import Settings


@pytest.fixture
def login_env():
    name = f'wellq_test_{uuid4().hex[:10]}'
    settings = Settings(mongo_uri='mongodb://127.0.0.1:27018', database=name,
                        jwt_secret='test-secret-' + 'a' * 32, demo_password='test-password')
    app = create_app(settings)
    with TestClient(app, base_url='http://127.0.0.1:8765') as client:
        yield client, app.state.db
        app.state.mongo.drop_database(name)


def test_patient_phone_two_step_login_registered_and_invited(login_env):
    client, db = login_env
    # Admin login para crear paciente invitado y probar bloqueo
    adm = client.post('/api/auth/staff/login', json={
        'role': 'admin', 'email': 'admin.alpha@wellq.test', 'password': 'test-password'
    })
    assert adm.status_code == 200
    admin_headers = {'Authorization': 'Bearer ' + adm.json()['access_token']}

    # 1. Paciente demo ya registrado: paso 1 (verificar número) -> paso 2 (teléfono + contraseña -> JWT)
    chk = client.post('/api/auth/patient/check-phone', json={'phone': '+44 20 7946 0001'})
    assert chk.status_code == 200
    assert chk.json()['status'] == 'registered'

    ok_demo = client.post('/api/auth/patient/login', json={'phone': '+44 20 7946 0001', 'password': 'test-password'})
    assert ok_demo.status_code == 200
    assert client.get('/api/me', headers={'Authorization': 'Bearer ' + ok_demo.json()['access_token']}).json()['role'] == 'patient'

    # Contraseña incorrecta -> 401
    bad = client.post('/api/auth/patient/login', json={'phone': '+44 20 7946 0001', 'password': 'wrong-password'})
    assert bad.status_code == 401

    # Número desconocido -> 404
    missing = client.post('/api/auth/patient/check-phone', json={'phone': '+56 9 9999 0000'})
    assert missing.status_code == 404
    assert missing.json()['detail'] == 'PATIENT_NOT_INVITED'

    # 2. Admin registra nuevo paciente con teléfono -> queda INVITADO y se genera código de 2h en invitation_codes
    phone = f'+56 9 8{uuid4().int % 10000000:07d}'
    pid = 'pac_' + uuid4().hex[:8]
    created = client.post('/api/v1/patients', json={
        'patient_id': pid, 'first_name': 'Mateo', 'last_name': 'Invitado', 'contact_phone': phone
    }, headers=admin_headers)
    assert created.status_code == 201
    created_data = created.json()
    inv_code = created_data.get('invitation_code')
    assert inv_code is not None and len(inv_code) == 9
    assert created_data.get('invitation_expires_at') is not None

    login_doc = db.logins.find_one({'phone_norm': normalize_phone(phone), 'role': 'patient'})
    assert login_doc is not None
    assert login_doc['invited'] is True
    assert login_doc['registered'] is False

    inv_doc = db.invitation_codes.find_one({'patient_id': pid, 'code': inv_code})
    assert inv_doc is not None
    assert inv_doc['patient_name'] == 'Mateo Invitado'
    assert inv_doc['phone_norm'] == normalize_phone(phone)
    assert inv_doc['status'] == 'pending'

    # Paso 1: check-phone devuelve status='invited'
    chk2 = client.post('/api/auth/patient/check-phone', json={'phone': phone})
    assert chk2.status_code == 200
    assert chk2.json()['status'] == 'invited'

    # Paso 2: código incorrecto -> 401 INVALID_INVITATION_CODE
    bad_inv = client.post('/api/auth/patient/verify-invitation', json={'phone': phone, 'code': 'XXXX-0000'})
    assert bad_inv.status_code == 401
    assert bad_inv.json()['detail'] == 'INVALID_INVITATION_CODE'

    # Código vencido (> 2 horas) -> 401 INVITATION_CODE_EXPIRED
    past = (datetime.now(timezone.utc) - timedelta(hours=3)).isoformat()
    db.invitation_codes.update_one({'_id': inv_doc['_id']}, {'$set': {'expires_at': past}})
    exp_inv = client.post('/api/auth/patient/verify-invitation', json={'phone': phone, 'code': inv_code})
    assert exp_inv.status_code == 401
    assert exp_inv.json()['detail'] == 'INVITATION_CODE_EXPIRED'

    # Admin re-emite un nuevo código válido por 2 horas
    reissued = client.post(f'/api/v1/patients/{pid}/invitation-code', headers=admin_headers)
    assert reissued.status_code == 201
    new_code = reissued.json()['invitation_code']
    assert new_code != inv_code

    # Paso 2 (válido): verify-invitation -> 200
    ok_inv = client.post('/api/auth/patient/verify-invitation', json={'phone': phone, 'code': new_code})
    assert ok_inv.status_code == 200
    assert ok_inv.json()['verified'] is True

    # Paso 3: activar sin código -> 401; activar con código válido -> crea contraseña y recibe JWT
    no_code_act = client.post('/api/auth/patient/login', json={'phone': phone, 'password': 'miClave123', 'activate': True})
    assert no_code_act.status_code == 401
    act = client.post('/api/auth/patient/login', json={
        'phone': phone, 'password': 'miClave123', 'activate': True, 'invitation_code': new_code
    })
    assert act.status_code == 200
    jwt_token = act.json()['access_token']
    me = client.get('/api/me', headers={'Authorization': 'Bearer ' + jwt_token})
    assert me.status_code == 200
    assert me.json()['role'] == 'patient'
    assert db.invitation_codes.find_one({'code': new_code})['status'] == 'used'

    # Ahora check-phone devuelve 'registered' y entra con su nueva contraseña
    assert client.post('/api/auth/patient/check-phone', json={'phone': phone}).json()['status'] == 'registered'
    relogin = client.post('/api/auth/patient/login', json={'phone': phone, 'password': 'miClave123'})
    assert relogin.status_code == 200

    # Si admin bloquea al paciente, check-phone devuelve 403 ACCOUNT_BLOCKED
    assert client.patch(f'/api/v1/patients/{pid}/block', json={'blocked': True}, headers=admin_headers).status_code == 200
    blk = client.post('/api/auth/patient/check-phone', json={'phone': phone})
    assert blk.status_code == 403
    assert blk.json()['detail'] == 'ACCOUNT_BLOCKED'


def test_staff_email_password_login_via_logins_collection(login_env):
    client, db = login_env
    for role in ('clinician', 'admin', 'operator'):
        email = f'{role}.alpha@wellq.test'
        assert db.logins.find_one({'email_norm': email, 'role': role}) is not None

        # Contraseña incorrecta -> 401
        bad = client.post('/api/auth/staff/login', json={'role': role, 'email': email, 'password': 'bad'})
        assert bad.status_code == 401

        # Rol incorrecto -> 401
        other_role = 'admin' if role != 'admin' else 'operator'
        wrong_role = client.post('/api/auth/staff/login', json={'role': other_role, 'email': email, 'password': 'test-password'})
        assert wrong_role.status_code == 401

        # Credenciales válidas -> JWT válido con rol correcto
        ok = client.post('/api/auth/staff/login', json={'role': role, 'email': email, 'password': 'test-password'})
        assert ok.status_code == 200
        me = client.get('/api/me', headers={'Authorization': 'Bearer ' + ok.json()['access_token']})
        assert me.status_code == 200
        assert me.json()['role'] == role


def test_admin_registers_clinician_and_operator_with_jwt_login(login_env):
    client, db = login_env
    adm = client.post('/api/auth/staff/login', json={
        'role': 'admin', 'email': 'admin.alpha@wellq.test', 'password': 'test-password'
    })
    assert adm.status_code == 200
    admin_headers = {'Authorization': 'Bearer ' + adm.json()['access_token']}

    # 1. Registrar médico desde Panel de registro
    cid = 'clin_' + uuid4().hex[:8]
    c_email = f'{cid}@wellq.test'
    c_res = client.post('/api/v1/clinicians', json={
        'clinician_id': cid, 'first_name': 'Dra. Elena', 'last_name': 'Vega',
        'email': c_email, 'password': 'claveMedico1', 'specialty': 'Kinesiología'
    }, headers=admin_headers)
    assert c_res.status_code == 201
    assert db.security_events.find_one({'client_id': 'demo_alpha', 'action': 'create_clinician', 'target_id': cid})
    # El nuevo médico puede iniciar sesión de inmediato con JWT
    c_login = client.post('/api/auth/staff/login', json={'role': 'clinician', 'email': c_email, 'password': 'claveMedico1'})
    assert c_login.status_code == 200
    assert client.get('/api/me', headers={'Authorization': 'Bearer ' + c_login.json()['access_token']}).json()['role'] == 'clinician'

    # 2. Registrar operador desde Panel de registro
    oid = 'op_' + uuid4().hex[:8]
    o_email = f'{oid}@wellq.test'
    o_res = client.post('/api/v1/operators', json={
        'operator_id': oid, 'first_name': 'Lucas', 'last_name': 'Paredes',
        'email': o_email, 'password': 'claveOperador1'
    }, headers=admin_headers)
    assert o_res.status_code == 201
    assert db.security_events.find_one({'client_id': 'demo_alpha', 'action': 'create_operator', 'target_id': oid})
    # El nuevo operador puede iniciar sesión de inmediato con JWT
    o_login = client.post('/api/auth/staff/login', json={'role': 'operator', 'email': o_email, 'password': 'claveOperador1'})
    assert o_login.status_code == 200
    assert client.get('/api/me', headers={'Authorization': 'Bearer ' + o_login.json()['access_token']}).json()['role'] == 'operator'

    # 3. Editar, bloquear/desbloquear y eliminar (soft-delete) médico con auditoría
    new_c_email = f'{cid}.edit@wellq.test'
    c_edit = client.patch(f'/api/v1/clinicians/{cid}', json={
        'first_name': 'Dra. Elena Editada', 'last_name': 'Vega', 'contact_email': new_c_email, 'specialty': 'Traumatología'
    }, headers=admin_headers)
    assert c_edit.status_code == 200
    assert c_edit.json()['contact_email'] == new_c_email
    assert db.security_events.find_one({'client_id': 'demo_alpha', 'action': 'edit_clinician', 'target_id': cid})

    assert client.patch(f'/api/v1/clinicians/{cid}/block', json={'blocked': True}, headers=admin_headers).status_code == 200
    assert db.security_events.find_one({'client_id': 'demo_alpha', 'action': 'block_clinician', 'target_id': cid})
    assert client.post('/api/auth/staff/login', json={'role': 'clinician', 'email': new_c_email, 'password': 'claveMedico1'}).status_code == 403

    assert client.patch(f'/api/v1/clinicians/{cid}/block', json={'blocked': False}, headers=admin_headers).status_code == 200
    assert db.security_events.find_one({'client_id': 'demo_alpha', 'action': 'unblock_clinician', 'target_id': cid})
    assert client.post('/api/auth/staff/login', json={'role': 'clinician', 'email': new_c_email, 'password': 'claveMedico1'}).status_code == 200

    assert client.delete(f'/api/v1/clinicians/{cid}', headers=admin_headers).status_code == 200
    assert db.security_events.find_one({'client_id': 'demo_alpha', 'action': 'delete_clinician', 'target_id': cid})
    assert all(c['clinician_id'] != cid for c in client.get('/api/v1/clinicians', headers=admin_headers).json()['results'])
    assert db.clinicians.find_one({'clinician_id': cid})['state'] == 'deleted'

    # 4. Listar, editar, bloquear/desbloquear y eliminar (soft-delete) operador con auditoría
    ops = client.get('/api/v1/operators', headers=admin_headers).json()['results']
    assert any(o['operator_id'] == oid for o in ops)
    new_o_email = f'{oid}.edit@wellq.test'
    o_edit = client.patch(f'/api/v1/operators/{oid}', json={
        'first_name': 'Lucas Editado', 'last_name': 'Paredes', 'email': new_o_email
    }, headers=admin_headers)
    assert o_edit.status_code == 200
    assert db.security_events.find_one({'client_id': 'demo_alpha', 'action': 'edit_operator', 'target_id': oid})

    assert client.patch(f'/api/v1/operators/{oid}/block', json={'blocked': True}, headers=admin_headers).status_code == 200
    assert db.security_events.find_one({'client_id': 'demo_alpha', 'action': 'block_operator', 'target_id': oid})
    assert client.post('/api/auth/staff/login', json={'role': 'operator', 'email': new_o_email, 'password': 'claveOperador1'}).status_code == 403

    assert client.patch(f'/api/v1/operators/{oid}/block', json={'blocked': False}, headers=admin_headers).status_code == 200
    assert db.security_events.find_one({'client_id': 'demo_alpha', 'action': 'unblock_operator', 'target_id': oid})

    assert client.delete(f'/api/v1/operators/{oid}', headers=admin_headers).status_code == 200
    assert db.security_events.find_one({'client_id': 'demo_alpha', 'action': 'delete_operator', 'target_id': oid})
    assert all(o['operator_id'] != oid for o in client.get('/api/v1/operators', headers=admin_headers).json()['results'])
    assert db.users.find_one({'subject.kind': 'operator', 'subject.id': oid})['state'] == 'deleted'
