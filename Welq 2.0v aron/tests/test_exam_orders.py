"""Pruebas end-to-end de órdenes de exámenes (exam_orders): Médico -> Paciente -> Operador + auditoría."""
from uuid import uuid4
import pytest
from fastapi.testclient import TestClient
from mvp.app import create_app
from mvp.range_review import synthetic_pdf
from mvp.settings import Settings


@pytest.fixture
def orders_env():
    name = f'wellq_test_orders_{uuid4().hex[:8]}'
    settings = Settings(mongo_uri='mongodb://127.0.0.1:27018', database=name,
                        jwt_secret='test-secret-' + 'o' * 32, demo_password='test-password')
    app = create_app(settings)
    with TestClient(app, base_url='http://127.0.0.1:8765') as client:
        yield client, app.state.db
        app.state.mongo.drop_database(name)


def _auth(client, role, email=None, phone=None):
    if role == 'patient':
        r = client.post('/api/auth/patient/login', json={'phone': phone, 'password': 'test-password'})
    else:
        r = client.post('/api/auth/staff/login', json={'role': role, 'email': email, 'password': 'test-password'})
    assert r.status_code == 200, r.text
    return {'Authorization': 'Bearer ' + r.json()['access_token']}


def test_exam_order_full_lifecycle_and_audit(orders_env):
    client, db = orders_env
    clin_h = _auth(client, 'clinician', email='clinician.alpha@wellq.test')
    pat_h = _auth(client, 'patient', phone='+44 20 7946 0001')
    unlinked_pat_h = _auth(client, 'patient', phone='+44 20 7946 0002')
    op_h = _auth(client, 'operator', email='operator.alpha@wellq.test')

    # Solo el médico puede solicitar órdenes; operador/paciente reciben 403
    assert client.post('/api/v1/exam-orders', json={
        'patient_id': 'patient_alpha', 'exam_name': 'Hemograma completo'
    }, headers=op_h).status_code == 403
    assert client.post('/api/v1/exam-orders', json={
        'patient_id': 'patient_alpha', 'exam_name': 'Hemograma completo'
    }, headers=pat_h).status_code == 403

    # Médico no puede solicitar examen para un paciente NO vinculado -> 404
    assert client.post('/api/v1/exam-orders', json={
        'patient_id': 'patient_alpha_unlinked', 'exam_name': 'Perfil lipídico'
    }, headers=clin_h).status_code == 404

    # 1. Médico crea orden para paciente vinculado -> nace en pending
    created = client.post('/api/v1/exam-orders', json={
        'patient_id': 'patient_alpha',
        'exam_name': 'Hemograma completo',
        'document_type': 'clinical_document',
        'notes': 'En ayunas 8 horas',
    }, headers=clin_h)
    assert created.status_code == 201, created.text
    order = created.json()
    oid = order['order_id']
    assert order['status'] == 'pending'
    assert order['exam_name'] == 'Hemograma completo'
    assert db.security_events.find_one({'client_id': 'demo_alpha', 'action': 'create_exam_order', 'target_id': oid})

    # 2. Paciente vinculado ve su orden; otro paciente NO la ve
    pat_orders = client.get('/api/v1/exam-orders', headers=pat_h).json()['results']
    assert [o['order_id'] for o in pat_orders] == [oid]
    assert client.get('/api/v1/exam-orders', headers=unlinked_pat_h).json()['results'] == []

    # 2b. Operador puede confirmar sin archivo, pero NO puede validar sin archivo -> 422 FILE_REQUIRED_TO_VALIDATE
    assert client.patch(f'/api/v1/exam-orders/{oid}/status', json={'status': 'validated'}, headers=op_h).status_code == 409
    c_res = client.patch(f'/api/v1/exam-orders/{oid}/status', json={'status': 'confirmed', 'note': 'Hora confirmada'}, headers=op_h)
    assert c_res.status_code == 200
    assert c_res.json()['status'] == 'confirmed'
    no_file_val = client.patch(f'/api/v1/exam-orders/{oid}/status', json={'status': 'validated'}, headers=op_h)
    assert no_file_val.status_code == 422
    assert no_file_val.json()['detail'] == 'FILE_REQUIRED_TO_VALIDATE'

    # 3. Paciente sube archivo realizado en centro externo a esa orden específica
    fake_pdf = synthetic_pdf()
    # Sin centro externo -> 422 CENTER_REQUIRED
    no_center = client.post(f'/api/v1/exam-orders/{oid}/upload', content=fake_pdf, headers={
        **pat_h, 'Content-Type': 'application/pdf', 'X-File-Name': 'hemograma.pdf',
    })
    assert no_center.status_code == 422
    assert no_center.json()['detail'] == 'CENTER_REQUIRED'

    up = client.post(f'/api/v1/exam-orders/{oid}/upload', content=fake_pdf, headers={
        **pat_h, 'Content-Type': 'application/pdf', 'X-File-Name': 'hemograma.pdf',
        'X-Origin-Center': 'Laboratorio%20Externo%20Sur',
    })
    assert up.status_code == 200, up.text
    up_order = up.json()
    assert up_order['filename'] == 'hemograma.pdf'
    assert up_order['origin'] == 'external'
    assert up_order['origin_center'] == 'Laboratorio Externo Sur'
    assert up_order['document_id'] is not None
    assert db.security_events.find_one({'client_id': 'demo_alpha', 'action': 'upload_exam_order_file', 'target_id': oid})

    # 4. Operador y Paciente propietario pueden visualizar el documento subido; otro paciente NO (404)
    op_file = client.get(f'/api/v1/exam-orders/{oid}/file', headers=op_h)
    assert op_file.status_code == 200
    assert op_file.headers['content-type'].startswith('application/pdf')
    assert op_file.content.startswith(b'%PDF')
    assert db.security_events.find_one({'client_id': 'demo_alpha', 'action': 'view_exam_order_file', 'target_id': oid})
    assert client.get(f'/api/v1/exam-orders/{oid}/file', headers=pat_h).status_code == 200
    assert client.get(f'/api/v1/exam-orders/{oid}/file', headers=unlinked_pat_h).status_code == 404

    # 5. Ahora que ya tiene archivo adjunto, el Operador SÍ puede validar
    op_orders = client.get('/api/v1/exam-orders', headers=op_h).json()['results']
    assert any(o['order_id'] == oid for o in op_orders)

    v_res = client.patch(f'/api/v1/exam-orders/{oid}/status', json={'status': 'validated', 'note': 'Archivo correcto'}, headers=op_h)
    assert v_res.status_code == 200
    assert v_res.json()['status'] == 'validated'

    # El documento vinculado en exam_documents también queda en validated y el evento queda en auditoría
    doc_in_db = db.exam_documents.find_one({'document_id': up_order['document_id']})
    assert doc_in_db is not None and doc_in_db['status'] == 'validated'
    assert db.security_events.count_documents({'client_id': 'demo_alpha', 'action': 'update_exam_order_status', 'target_id': oid}) == 2
