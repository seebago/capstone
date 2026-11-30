"""Contrato de pacientes, asignación y exámenes (docs/CONTRATO_API_PACIENTES_EXAMENES.md).

Integración contra MongoDB REAL local (igual que test_mvp.py), con una base
wellq_test_* única por módulo que se elimina al terminar.
"""
import os
from uuid import uuid4
import pytest
from fastapi.testclient import TestClient
from pymongo import MongoClient
from mvp.app import create_app
from mvp.settings import Settings
from mvp.security import PERMISSIONS

ROLES = ['patient.alpha', 'clinician.alpha', 'admin.alpha', 'operator.alpha',
         'patient.beta', 'clinician.beta', 'admin.beta', 'operator.beta']


@pytest.fixture(scope='module')
def setup():
    uri = os.getenv('WELLQ_TEST_MONGO_URI', 'mongodb://127.0.0.1:27018')
    name = 'wellq_test_' + uuid4().hex
    config = Settings(uri, name, 'test-secret-only-' + uuid4().hex, 'OnlySyntheticTesting!42')
    mongo = MongoClient(uri, serverSelectionTimeoutMS=3000)
    mongo.admin.command('ping')  # Sin mock: si no hay MongoDB, la prueba falla explícitamente.
    with TestClient(create_app(config)) as client:
        headers = {}
        for role in ROLES:
            response = client.post('/api/session', json={'email': role + '@wellq.test', 'password': config.demo_password})
            assert response.status_code == 200, (role, response.text)
            headers[role] = {'Authorization': 'Bearer ' + response.json()['access_token']}
        yield client, mongo[name], headers
    assert name.startswith('wellq_test_')
    mongo.drop_database(name)
    mongo.close()


# --- 1. Roles nuevos -----------------------------------------------------------

def test_permissions_match_contract():
    assert PERMISSIONS['operator'] == {'exam:create_external', 'patient:read'}
    assert PERMISSIONS['admin'] == {'patient:create', 'patient:read', 'patient:search',
                                    'care_team:assign', 'care_team:read', 'user:manage'}
    assert {'exam:create_internal', 'exam:create_external_assigned', 'patient:read_assigned'} <= PERMISSIONS['clinician']
    assert PERMISSIONS['patient'] == {'exam:read', 'exam:create', 'exam:confirm'}


def test_new_roles_sign_in_with_tenant_from_token(setup):
    client, _, headers = setup
    for role, tenant in [('admin.alpha', 'demo_alpha'), ('operator.beta', 'demo_beta')]:
        me = client.get('/api/me', headers=headers[role]).json()
        assert me['role'] == role.split('.')[0] and me['client_id'] == tenant


def test_new_roles_cannot_use_existing_exam_routes(setup):
    client, _, headers = setup
    for role in ['admin.alpha', 'operator.alpha']:
        assert client.get('/api/patients', headers=headers[role]).status_code == 403
        assert client.get('/api/v1/exam-documents', headers=headers[role]).status_code == 403
        assert client.get('/api/v1/clinical-tests', headers=headers[role]).status_code == 403
