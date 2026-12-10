"""Pruebas de gestión de pacientes por admin (editar, bloquear, soft-delete) y auditoría."""
from uuid import uuid4
import pytest
from tests.test_patients_contract import setup, new_patient, search, staff_upload  # noqa: F401


def test_admin_edit_block_soft_delete_and_audit(setup):
    client, db, headers = setup
    created = new_patient(setup, first_name='Camila', last_name='Rojas', document_id='18.111.222-3').json()
    pid = created['patient_id']

    # 1. Editar paciente
    edited = client.patch(f'/api/v1/patients/{pid}', json={
        'first_name': 'Camila Paz', 'last_name': 'Rojas Silva',
        'document_id': '18.111.222-4', 'contact_email': 'camila@wellq.test'
    }, headers=headers['admin.alpha'])
    assert edited.status_code == 200
    assert edited.json()['first_name'] == 'Camila Paz'
    assert edited.json()['document_id'] == '18.111.222-4'
    assert edited.json()['contact_email'] == 'camila@wellq.test'
    assert db.security_events.find_one({'client_id': 'demo_alpha', 'action': 'edit_patient', 'target_id': pid})

    # 2. Bloquear y desbloquear paciente
    blocked = client.patch(f'/api/v1/patients/{pid}/block', json={'blocked': True}, headers=headers['admin.alpha'])
    assert blocked.status_code == 200
    assert blocked.json()['state'] == 'blocked'
    assert db.security_events.find_one({'client_id': 'demo_alpha', 'action': 'block_patient', 'target_id': pid})

    unblocked = client.patch(f'/api/v1/patients/{pid}/block', json={'blocked': False}, headers=headers['admin.alpha'])
    assert unblocked.status_code == 200
    assert unblocked.json()['state'] == 'active'
    assert db.security_events.find_one({'client_id': 'demo_alpha', 'action': 'unblock_patient', 'target_id': pid})

    # 3. Subida de examen queda registrada en auditoría (security_events)
    up = staff_upload(setup, 'operator.alpha', pid, 'external', center='Centro Externo Demo')
    assert up.status_code == 201
    assert db.security_events.find_one({'client_id': 'demo_alpha', 'action': 'upload_document',
                                        'target_id': up.json()['document_id']})

    # 4. Soft-delete: desaparece del front (búsqueda), pero sigue en MongoDB y queda en auditoría
    deleted = client.delete(f'/api/v1/patients/{pid}', headers=headers['admin.alpha'])
    assert deleted.status_code == 200
    assert deleted.json()['soft_deleted'] is True
    assert pid not in [p['patient_id'] for p in search(setup, 'admin.alpha', {'query': pid}).json()['results']]
    raw_in_mongo = db.patients.find_one({'client_id': 'demo_alpha', 'patient_id': pid})
    assert raw_in_mongo is not None
    assert raw_in_mongo['state'] == 'deleted'
    assert raw_in_mongo.get('deleted_at')
    assert db.security_events.find_one({'client_id': 'demo_alpha', 'action': 'delete_patient', 'target_id': pid})


def test_non_admin_and_cross_tenant_cannot_edit_block_or_delete(setup):
    client, _, headers = setup
    pid = new_patient(setup, first_name='Diego', last_name='Test' + uuid4().hex[:6]).json()['patient_id']
    for role in ['operator.alpha', 'clinician.alpha', 'patient.alpha']:
        assert client.patch(f'/api/v1/patients/{pid}', json={'first_name': 'X', 'last_name': 'Y'},
                            headers=headers[role]).status_code == 403
        assert client.patch(f'/api/v1/patients/{pid}/block', json={'blocked': True},
                            headers=headers[role]).status_code == 403
        assert client.delete(f'/api/v1/patients/{pid}', headers=headers[role]).status_code == 403
    # Admin de otra clínica recibe 404
    assert client.patch(f'/api/v1/patients/{pid}', json={'first_name': 'X', 'last_name': 'Y'},
                        headers=headers['admin.beta']).status_code == 404
    assert client.patch(f'/api/v1/patients/{pid}/block', json={'blocked': True},
                        headers=headers['admin.beta']).status_code == 404
    assert client.delete(f'/api/v1/patients/{pid}', headers=headers['admin.beta']).status_code == 404
