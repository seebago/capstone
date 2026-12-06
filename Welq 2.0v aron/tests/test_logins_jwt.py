"""Pruebas de colección logins y flujos JWT por rol (paciente 2 pasos, médico, admin, operador)."""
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

    # 2. Admin registra nuevo paciente con teléfono -> queda INVITADO en colección logins
    phone = f'+56 9 8{uuid4().int % 10000000:07d}'
    pid = 'pac_' + uuid4().hex[:8]
    created = client.post('/api/v1/patients', json={
        'patient_id': pid, 'first_name': 'Mateo', 'last_name': 'Invitado', 'contact_phone': phone
    }, headers=admin_headers)
    assert created.status_code == 201
    login_doc = db.logins.find_one({'phone_norm': normalize_phone(phone), 'role': 'patient'})
    assert login_doc is not None
    assert login_doc['invited'] is True
    assert login_doc['registered'] is False

    # Paso 1: check-phone devuelve status='invited'
    chk2 = client.post('/api/auth/patient/check-phone', json={'phone': phone})
    assert chk2.status_code == 200
    assert chk2.json()['status'] == 'invited'

    # Paso 2: activa su cuenta creando contraseña -> recibe JWT válido
    act = client.post('/api/auth/patient/login', json={'phone': phone, 'password': 'miClave123', 'activate': True})
    assert act.status_code == 200
    jwt_token = act.json()['access_token']
    me = client.get('/api/me', headers={'Authorization': 'Bearer ' + jwt_token})
    assert me.status_code == 200
    assert me.json()['role'] == 'patient'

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
