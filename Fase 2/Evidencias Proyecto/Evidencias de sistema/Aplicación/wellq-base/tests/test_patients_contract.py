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


# --- 2. Alta de paciente ---------------------------------------------------------

def new_patient(setup, role='admin.alpha', **changes):
    client, _, headers = setup
    body = {'patient_id': 'pac_' + uuid4().hex[:10], 'first_name': 'Paciente', 'last_name': 'Ficticio',
            'document_id': '11.111.111-1', 'birth_date': '1990-05-14',
            'contact_email': 'ficticio@wellq.test', **changes}
    return client.post('/api/v1/patients', json=body, headers=headers[role])


def test_admin_creates_patient_in_own_tenant(setup):
    _, db, _ = setup
    response = new_patient(setup)
    assert response.status_code == 201, response.text
    data = response.json()
    assert data['linked_clinician_ids'] == [] and data['birth_date'] == '1990-05-14'
    stored = db.patients.find_one({'patient_id': data['patient_id']})
    assert stored['client_id'] == 'demo_alpha'
    assert db.security_events.find_one({'action': 'create_patient', 'target_id': data['patient_id'],
                                        'actor_id': 'user_admin_alpha', 'result': 'success'})


def test_create_patient_rejects_tenant_in_body_and_bad_input(setup):
    assert new_patient(setup, client_id='demo_beta').status_code == 422
    assert new_patient(setup, patient_id='con espacios').status_code == 422
    assert new_patient(setup, birth_date='2999-01-01').status_code == 422
    assert new_patient(setup, contact_email='no-es-correo').status_code == 422


def test_only_admin_creates_patients(setup):
    for role in ['operator.alpha', 'clinician.alpha', 'patient.alpha']:
        response = new_patient(setup, role=role)
        assert response.status_code == 403 and response.json()['detail'] == 'PERMISSION_DENIED', role


def test_duplicate_patient_in_same_tenant_is_409(setup):
    pid = 'pac_dup_' + uuid4().hex[:6]
    assert new_patient(setup, patient_id=pid).status_code == 201
    again = new_patient(setup, patient_id=pid)
    assert again.status_code == 409 and again.json()['detail'] == 'PATIENT_ALREADY_EXISTS'


def test_same_logical_patient_id_in_two_tenants_does_not_collide(setup):
    """Prueba prioritaria 5: el índice único es compuesto por client_id."""
    _, db, _ = setup
    pid = 'pac_shared_' + uuid4().hex[:6]
    assert new_patient(setup, role='admin.alpha', patient_id=pid).status_code == 201
    assert new_patient(setup, role='admin.beta', patient_id=pid).status_code == 201
    assert sorted(p['client_id'] for p in db.patients.find({'patient_id': pid})) == ['demo_alpha', 'demo_beta']


def test_admin_created_patient_does_not_break_existing_clinician_route(setup):
    client, _, headers = setup
    assert new_patient(setup).status_code == 201
    assert client.get('/api/patients', headers=headers['clinician.alpha']).status_code == 200


# --- 3. Búsqueda de pacientes (admin/operador) -------------------------------------

def search(setup, role, params=None):
    client, _, headers = setup
    return client.get('/api/v1/patients', params=params or {}, headers=headers[role])


def test_admin_and_operator_search_by_name_and_document(setup):
    tag = uuid4().hex[:8]
    created = new_patient(setup, first_name='Josefa', last_name='Buscable' + tag, document_id='22.333.444-' + tag[:1]).json()
    for role in ['admin.alpha', 'operator.alpha']:
        by_name = search(setup, role, {'query': 'josefa buscable' + tag}).json()['results']
        assert [r['patient_id'] for r in by_name] == [created['patient_id']], role
        by_document = search(setup, role, {'query': '22.333.444-' + tag[:1]}).json()['results']
        assert created['patient_id'] in [r['patient_id'] for r in by_document], role


def test_search_is_scoped_to_token_tenant(setup):
    tag = uuid4().hex[:8]
    new_patient(setup, role='admin.beta', last_name='SoloBeta' + tag)
    assert search(setup, 'admin.alpha', {'query': 'SoloBeta' + tag}).json()['results'] == []
    assert len(search(setup, 'admin.beta', {'query': 'SoloBeta' + tag}).json()['results']) == 1


def test_search_rejects_tenant_param_and_regex_injection(setup):
    assert search(setup, 'admin.alpha', {'query': 'x', 'client_id': 'demo_beta'}).status_code == 422
    # Un patrón regex se busca literalmente, no como expresión: no devuelve "todo".
    assert search(setup, 'admin.alpha', {'query': '.*'}).json()['results'] == []


def test_clinician_and_patient_cannot_use_admin_search(setup):
    for role in ['clinician.alpha', 'patient.alpha']:
        assert search(setup, role).status_code == 403, role


# --- 4. Ficha de paciente con 404 unificado ----------------------------------------

def read(setup, role, patient_id):
    client, _, headers = setup
    return client.get('/api/v1/patients/' + patient_id, headers=headers[role])


def test_admin_and_operator_read_any_patient_of_their_tenant(setup):
    pid = new_patient(setup).json()['patient_id']
    for role in ['admin.alpha', 'operator.alpha']:
        response = read(setup, role, pid)
        assert response.status_code == 200 and response.json()['patient_id'] == pid, role


def test_cross_tenant_read_is_404_not_403(setup):
    """Prueba prioritaria 1 (lectura): otro tenant recibe 404, no 403."""
    pid = new_patient(setup, role='admin.beta').json()['patient_id']
    for role in ['admin.alpha', 'operator.alpha', 'clinician.alpha']:
        response = read(setup, role, pid)
        assert response.status_code == 404 and response.json()['detail'] == 'PATIENT_NOT_FOUND', role
    # El clínico beta tampoco lo ve todavía: existe en su tenant pero sin vínculo.
    assert read(setup, 'clinician.beta', pid).json()['detail'] == 'PATIENT_NOT_FOUND'


def test_unlinked_patient_is_404_for_clinician_same_as_missing(setup):
    """Prueba prioritaria 2: sin vínculo -> mismo 404 que si no existiera."""
    unlinked = read(setup, 'clinician.alpha', 'patient_alpha_unlinked')
    missing = read(setup, 'clinician.alpha', 'no_existe_' + uuid4().hex[:6])
    assert unlinked.status_code == missing.status_code == 404
    assert unlinked.json() == missing.json() == {'detail': 'PATIENT_NOT_FOUND'}
    # Con vínculo sembrado sí lo ve.
    assert read(setup, 'clinician.alpha', 'patient_alpha').status_code == 200


def test_patient_role_cannot_read_patient_records(setup):
    assert read(setup, 'patient.alpha', 'patient_alpha').status_code == 403


# --- 5. Asignación paciente-clínico (cierra ST-027) --------------------------------

def link(setup, patient_id, clinician_id='clinician_alpha', role='admin.alpha'):
    client, _, headers = setup
    return client.post('/api/v1/care-team-links', json={'patient_id': patient_id, 'clinician_id': clinician_id},
                       headers=headers[role])


def test_end_to_end_admin_creates_patient_links_and_clinician_sees_it(setup):
    """Prueba prioritaria 4: admin crea paciente -> crea vínculo -> recién ahí el clínico lo ve."""
    client, db, headers = setup
    pid = new_patient(setup, first_name='Flujo', last_name='Completo').json()['patient_id']
    assert read(setup, 'clinician.alpha', pid).status_code == 404
    old_route = [p['patient_id'] for p in client.get('/api/patients', headers=headers['clinician.alpha']).json()]
    assert pid not in old_route

    created = link(setup, pid)
    assert created.status_code == 201, created.text
    assert created.json()['clinic_id'] == 'clinic_alpha' and created.json()['state'] == 'active'
    assert db.security_events.find_one({'action': 'assign_care_team', 'target_id': created.json()['link_id']})

    assert read(setup, 'clinician.alpha', pid).json()['linked_clinician_ids'] == ['clinician_alpha']
    old_route = [p['patient_id'] for p in client.get('/api/patients', headers=headers['clinician.alpha']).json()]
    assert pid in old_route  # la ruta existente del clínico también lo refleja
    # El clínico de otro tenant sigue sin verlo.
    assert read(setup, 'clinician.beta', pid).status_code == 404


def test_duplicate_link_is_409(setup):
    pid = new_patient(setup).json()['patient_id']
    assert link(setup, pid).status_code == 201
    again = link(setup, pid)
    assert again.status_code == 409 and again.json()['detail'] == 'LINK_ALREADY_EXISTS'


def test_link_requires_patient_and_clinician_in_admin_tenant(setup):
    alpha_patient = new_patient(setup).json()['patient_id']
    beta_patient = new_patient(setup, role='admin.beta').json()['patient_id']
    assert link(setup, beta_patient).json()['detail'] == 'PATIENT_NOT_FOUND'
    assert link(setup, alpha_patient, clinician_id='clinician_beta').json()['detail'] == 'CLINICIAN_NOT_FOUND'
    assert link(setup, alpha_patient, clinician_id='no_existe').status_code == 404


def test_only_admin_assigns_and_tenant_cannot_be_injected(setup):
    pid = new_patient(setup).json()['patient_id']
    for role in ['operator.alpha', 'clinician.alpha', 'patient.alpha']:
        assert link(setup, pid, role=role).status_code == 403, role
    client, _, headers = setup
    forged = client.post('/api/v1/care-team-links', headers=headers['admin.alpha'],
                         json={'patient_id': pid, 'clinician_id': 'clinician_alpha', 'client_id': 'demo_beta'})
    assert forged.status_code == 422


def test_same_logical_link_in_two_tenants_does_not_collide(setup):
    """Prueba prioritaria 5 en care_team_links: mismo par lógico, tenants distintos."""
    pid = 'pac_link_' + uuid4().hex[:6]
    assert new_patient(setup, role='admin.alpha', patient_id=pid).status_code == 201
    assert new_patient(setup, role='admin.beta', patient_id=pid).status_code == 201
    assert link(setup, pid, 'clinician_alpha', 'admin.alpha').status_code == 201
    assert link(setup, pid, 'clinician_beta', 'admin.beta').status_code == 201


# --- 6. Listado de vínculos ----------------------------------------------------------

def links(setup, role='admin.alpha', **params):
    client, _, headers = setup
    return client.get('/api/v1/care-team-links', params=params, headers=headers[role])


def test_list_links_filters_by_patient_and_clinician(setup):
    pid = new_patient(setup).json()['patient_id']
    created = link(setup, pid).json()
    by_patient = links(setup, patient_id=pid).json()['results']
    assert [l['link_id'] for l in by_patient] == [created['link_id']]
    by_clinician = [l['patient_id'] for l in links(setup, clinician_id='clinician_alpha').json()['results']]
    assert pid in by_clinician and 'patient_alpha' in by_clinician  # incluye el vínculo sembrado
    both = links(setup, patient_id=pid, clinician_id='clinician_alpha').json()['results']
    assert len(both) == 1


def test_list_links_is_scoped_to_tenant(setup):
    beta = links(setup, role='admin.beta').json()['results']
    assert beta and all(l['clinician_id'] == 'clinician_beta' for l in beta)
    assert links(setup, role='admin.alpha', clinician_id='clinician_beta').json()['results'] == []


def test_list_links_rejects_tenant_param_and_other_roles(setup):
    assert links(setup, client_id='demo_beta').status_code == 422
    assert links(setup, patient_id='no valido!').status_code == 422
    for role in ['operator.alpha', 'clinician.alpha', 'patient.alpha']:
        assert links(setup, role=role).status_code == 403, role


# --- 7. Exámenes con origen (interno/externo) ------------------------------------------

from mvp.range_review import synthetic_pdf  # noqa: E402  (PDF sintético válido ya usado en test_mvp)


def staff_upload(setup, role, patient_id, origin, center=None, key=None, data=None,
                 name='examen-ficticio.pdf', media='application/pdf', document_type=None):
    client, _, headers = setup
    extra = {'X-Exam-Origin': origin} if origin else {}
    if center is not None:
        extra['X-Origin-Center'] = center
    if document_type is not None:
        extra['X-Document-Type'] = document_type
    return client.post(f'/api/v1/patients/{patient_id}/exam-documents', content=data or synthetic_pdf(),
                       headers={**headers[role], 'Content-Type': media, 'X-File-Name': name,
                                'Idempotency-Key': key or uuid4().hex, **extra})


def test_operator_creating_internal_exam_gets_explicit_403(setup):
    """Prueba prioritaria 3: operador con origin='internal' -> 403 explícito, no 422."""
    _, db, _ = setup
    for center in (None, 'Centro Externo'):  # aunque además el payload sea inválido para el validador
        response = staff_upload(setup, 'operator.alpha', 'patient_alpha', 'internal', center)
        assert response.status_code == 403 and response.json()['detail'] == 'ORIGIN_NOT_ALLOWED'
    assert db.security_events.find_one({'action': 'upload_document', 'actor_id': 'user_operator_alpha',
                                        'result': 'denied'})


def test_operator_uploads_external_exam_for_any_patient_of_tenant(setup):
    client, db, headers = setup
    # Sin vínculo con nadie: el operador igual puede (es su rol); el centro admite tildes (percent-encoding).
    response = staff_upload(setup, 'operator.alpha', 'patient_alpha_unlinked', 'external', 'Cl%C3%ADnica%20%C3%91u%C3%B1oa')
    assert response.status_code == 201, response.text
    data = response.json()
    assert data['origin'] == 'external' and data['origin_center'] == 'Clínica Ñuñoa'
    assert data['created_by_role'] == 'operator' and data['patient_id'] == 'patient_alpha_unlinked'
    stored = db.exam_documents.find_one({'document_id': data['document_id']})
    assert stored['client_id'] == 'demo_alpha' and stored['created_by'] == 'user_operator_alpha'


def test_external_requires_center_and_internal_rejects_center(setup):
    assert staff_upload(setup, 'operator.alpha', 'patient_alpha', 'external').status_code == 422
    assert staff_upload(setup, 'clinician.alpha', 'patient_alpha', 'internal', 'Centro X').status_code == 422
    assert staff_upload(setup, 'clinician.alpha', 'patient_alpha', 'otro').status_code == 422
    assert staff_upload(setup, 'clinician.alpha', 'patient_alpha', None).status_code == 422


def test_clinician_uploads_internal_and_external_only_for_linked_patients(setup):
    client, _, headers = setup
    internal = staff_upload(setup, 'clinician.alpha', 'patient_alpha', 'internal')
    assert internal.status_code == 201 and internal.json()['origin_center'] is None
    external = staff_upload(setup, 'clinician.alpha', 'patient_alpha', 'external', 'Laboratorio Ficticio')
    assert external.status_code == 201
    # Aparecen en la bandeja existente del clínico y del paciente.
    ids = {d['document_id'] for d in client.get('/api/v1/exam-documents', headers=headers['clinician.alpha']).json()}
    assert {internal.json()['document_id'], external.json()['document_id']} <= ids
    ids = {d['document_id'] for d in client.get('/api/v1/exam-documents', headers=headers['patient.alpha']).json()}
    assert internal.json()['document_id'] in ids
    # Sin vínculo: mismo 404 que inexistente.
    response = staff_upload(setup, 'clinician.alpha', 'patient_alpha_unlinked', 'internal')
    assert response.status_code == 404 and response.json()['detail'] == 'PATIENT_NOT_FOUND'


def test_cross_tenant_exam_creation_is_404(setup):
    """Prueba prioritaria 1 (creación): clínico/operador de A no crea examen de paciente de B."""
    for role, origin, center in [('clinician.alpha', 'internal', None), ('operator.alpha', 'external', 'Centro')]:
        response = staff_upload(setup, role, 'patient_beta', origin, center)
        assert response.status_code == 404 and response.json()['detail'] == 'PATIENT_NOT_FOUND', role


def test_staff_upload_rejects_spoofing_and_other_roles(setup):
    client, _, headers = setup
    forged = client.post('/api/v1/patients/patient_alpha/exam-documents?client_id=demo_beta', content=synthetic_pdf(),
                         headers={**headers['operator.alpha'], 'Content-Type': 'application/pdf',
                                  'X-File-Name': 'a.pdf', 'Idempotency-Key': uuid4().hex,
                                  'X-Exam-Origin': 'external', 'X-Origin-Center': 'Centro'})
    assert forged.status_code == 422
    assert staff_upload(setup, 'admin.alpha', 'patient_alpha', 'external', 'Centro').status_code == 403
    assert staff_upload(setup, 'patient.alpha', 'patient_alpha', 'external', 'Centro').status_code == 403
    # El contenido se sigue validando con validate_document (HTML disfrazado de PDF -> 422).
    fake = staff_upload(setup, 'operator.alpha', 'patient_alpha', 'external', 'Centro', data=b'<html>x</html>')
    assert fake.status_code == 422


def test_staff_upload_idempotency(setup):
    key = uuid4().hex
    a = staff_upload(setup, 'operator.alpha', 'patient_alpha', 'external', 'Centro A', key=key)
    b = staff_upload(setup, 'operator.alpha', 'patient_alpha', 'external', 'Centro A', key=key)
    assert a.status_code == 201 and a.json()['document_id'] == b.json()['document_id']
    c = staff_upload(setup, 'operator.alpha', 'patient_alpha', 'external', 'Centro B', key=key)
    assert c.status_code == 409 and c.json()['detail'] == 'IDEMPOTENCY_CONFLICT'


# --- 8. video/mp4 en validate_document --------------------------------------------------

from mvp.documents import validate_document  # noqa: E402


def box(kind, payload=b''):
    return (8 + len(payload)).to_bytes(4, 'big') + kind + payload


def mp4(brand=b'isom', with_moov=True):
    ftyp = box(b'ftyp', brand + (0x200).to_bytes(4, 'big') + b'isommp41')
    return ftyp + (box(b'moov', box(b'mvhd', bytes(20))) if with_moov else b'') + box(b'mdat', bytes(64))


def test_validate_document_accepts_minimal_mp4():
    assert validate_document('clip.mp4', 'video/mp4', mp4()) == ('clip.mp4', 'video/mp4')


def test_validate_document_rejects_fake_or_malformed_mp4():
    bad = {
        'html disfrazado': b'<html><script>x</script></html>',
        'quicktime': mp4(brand=b'qt  '),
        'sin moov': mp4(with_moov=False),
        'caja truncada': mp4()[:-10],
        'tamaño menor a 8': mp4() + (4).to_bytes(4, 'big') + b'free',
    }
    for label, data in bad.items():
        try:
            validate_document('clip.mp4', 'video/mp4', data)
        except ValueError as error:
            assert str(error) == 'INVALID_DOCUMENT', label
        else:
            raise AssertionError('debió rechazar: ' + label)
    # Tipo declarado distinto a la extensión sigue rechazado como antes.
    try:
        validate_document('clip.mp4', 'application/pdf', mp4())
    except ValueError as error:
        assert str(error) == 'UNSUPPORTED_FILE_TYPE'


def test_operator_uploads_external_video(setup):
    response = staff_upload(setup, 'operator.alpha', 'patient_alpha', 'external', 'Centro Imagen',
                            data=mp4(), name='marcha.mp4', media='video/mp4')
    assert response.status_code == 201, response.text
    assert response.json()['content_type'] == 'video/mp4'


def test_patient_route_also_accepts_mp4_and_range_review_reports_unsupported(setup):
    """Efecto lateral explícito: validate_document es compartido con la carga del paciente."""
    client, _, headers = setup
    uploaded = client.post('/api/v1/exam-documents', content=mp4(),
                           headers={**headers['patient.alpha'], 'Content-Type': 'video/mp4',
                                    'X-File-Name': 'video.mp4', 'Idempotency-Key': uuid4().hex})
    assert uploaded.status_code == 201, uploaded.text
    review = client.post(f"/api/v1/exam-documents/{uploaded.json()['document_id']}/range-review",
                         headers=headers['clinician.alpha'])
    assert review.status_code == 200 and review.json()['outcome'] == 'unsupported'


# --- Radiografías (imagen, sin valores numéricos de referencia) -------------------------

def xray_image(fmt='PNG'):
    """Imagen sintética en escala de grises que simula una radiografía (sin datos reales)."""
    from io import BytesIO
    from PIL import Image, ImageDraw
    image = Image.new('L', (256, 320), 10)
    draw = ImageDraw.Draw(image)
    draw.ellipse((60, 40, 196, 280), fill=170)   # silueta torácica ficticia
    draw.rectangle((122, 40, 134, 280), fill=230)  # "columna" ficticia
    output = BytesIO()
    image.save(output, format=fmt)
    return output.getvalue()


def test_xray_png_uploaded_with_origin_is_stored_as_xray(setup):
    _, db, _ = setup
    response = staff_upload(setup, 'operator.alpha', 'patient_alpha', 'external', 'Centro de Imagenolog%C3%ADa Ficticio',
                            data=xray_image(), name='radiografia-torax.png', media='image/png',
                            document_type='xray_image')
    assert response.status_code == 201, response.text
    data = response.json()
    assert data['document_type'] == 'xray_image' and data['content_type'] == 'image/png'
    assert data['origin'] == 'external' and data['origin_center'] == 'Centro de Imagenología Ficticio'
    stored = db.exam_documents.find_one({'document_id': data['document_id']})
    assert stored['document_type'] == 'xray_image' and stored['file_kind'] == 'image'
    assert stored['client_id'] == 'demo_alpha' and stored['clinician_ids'] == ['clinician_alpha']


def test_xray_range_review_is_unsupported_and_changes_nothing(setup):
    """Una radiografía no tiene valores de referencia: la lectura de rangos responde 'unsupported'."""
    client, db, headers = setup
    doc = staff_upload(setup, 'clinician.alpha', 'patient_alpha', 'internal', data=xray_image('JPEG'),
                       name='radiografia-rodilla.jpg', media='image/jpeg', document_type='xray_image').json()
    assert doc['document_type'] == 'xray_image'
    review = client.post(f"/api/v1/exam-documents/{doc['document_id']}/range-review", headers=headers['clinician.alpha'])
    assert review.status_code == 200
    body = review.json()
    assert body['outcome'] == 'unsupported' and body['measurements'] == [] and body['diagnosis'] is None
    stored = db.exam_documents.find_one({'document_id': doc['document_id']})
    assert stored['status'] == 'received' and stored['revision'] == 1  # la lectura no valida ni cambia la revisión
    assert stored['audit'][-1]['action'] == 'document_range_review'


def test_clinician_sees_downloads_and_reviews_xray_like_any_exam(setup):
    client, _, headers = setup
    original = xray_image()
    doc = staff_upload(setup, 'operator.alpha', 'patient_alpha', 'external', 'Centro Imagen',
                       data=original, name='radiografia.png', media='image/png', document_type='xray_image').json()
    listed = {d['document_id']: d for d in client.get('/api/v1/exam-documents', headers=headers['clinician.alpha']).json()}
    assert listed[doc['document_id']]['document_type'] == 'xray_image'
    downloaded = client.get(f"/api/v1/exam-documents/{doc['document_id']}/file", headers=headers['clinician.alpha'])
    assert downloaded.status_code == 200 and downloaded.content == original
    assert downloaded.headers['content-type'] == 'image/png'
    # El paciente también la ve en su bandeja.
    mine = {d['document_id'] for d in client.get('/api/v1/exam-documents', headers=headers['patient.alpha']).json()}
    assert doc['document_id'] in mine
    # Flujo de revisión existente: el clínico confirma y valida la radiografía.
    for action, revision in (('confirm', 1), ('validate', 2)):
        result = client.patch(f"/api/v1/exam-documents/{doc['document_id']}/review", headers={
            **headers['clinician.alpha'], 'Idempotency-Key': uuid4().hex},
            json={'action': action, 'expected_revision': revision, 'reason': ''})
        assert result.status_code == 200, result.text
    assert result.json()['status'] == 'validated'


def test_xray_must_be_an_image_and_type_is_closed(setup):
    assert staff_upload(setup, 'clinician.alpha', 'patient_alpha', 'internal',
                        document_type='xray_image').status_code == 422  # PDF no es radiografía
    from_video = staff_upload(setup, 'clinician.alpha', 'patient_alpha', 'internal', data=mp4(),
                              name='a.mp4', media='video/mp4', document_type='xray_image')
    assert from_video.status_code == 422
    assert staff_upload(setup, 'clinician.alpha', 'patient_alpha', 'internal',
                        document_type='resonancia').status_code == 422
    # Sin header: tipo genérico, como antes.
    default = staff_upload(setup, 'clinician.alpha', 'patient_alpha', 'internal')
    assert default.status_code == 201 and default.json()['document_type'] == 'clinical_document'


# --- Revisión y asignación siempre dentro de la misma clínica ---------------------------

def test_admin_no_puede_vincular_paciente_y_clinico_de_clinicas_distintas(setup):
    """El clínico asignado pertenece a la misma clínica que el paciente y el admin."""
    _, db, _ = setup
    alpha_patient = new_patient(setup, role='admin.alpha').json()['patient_id']
    beta_patient = new_patient(setup, role='admin.beta').json()['patient_id']
    cases = [('admin.alpha', alpha_patient, 'clinician_beta', 'CLINICIAN_NOT_FOUND'),  # clínico de otra clínica
             ('admin.beta', beta_patient, 'clinician_alpha', 'CLINICIAN_NOT_FOUND'),
             ('admin.alpha', beta_patient, 'clinician_alpha', 'PATIENT_NOT_FOUND'),     # paciente de otra clínica
             ('admin.alpha', beta_patient, 'clinician_beta', 'PATIENT_NOT_FOUND')]      # ambos ajenos
    for role, patient_id, clinician_id, code in cases:
        response = link(setup, patient_id, clinician_id, role)
        assert response.status_code == 404 and response.json()['detail'] == code, (role, patient_id, clinician_id)
    assert db.care_team_links.count_documents({'patient_id': {'$in': [alpha_patient, beta_patient]}}) == 0


def test_clinico_nunca_ve_examenes_de_pacientes_de_otra_clinica(setup):
    """Aunque un vínculo erróneo en la BD apunte a un patient_id válido de otra clínica,
    toda consulta va filtrada por el client_id del token: el clínico no ve nada ajeno."""
    client, db, headers = setup
    beta_doc = staff_upload(setup, 'operator.beta', 'patient_beta', 'external', 'Centro Beta',
                            data=xray_image(), name='rx-beta.png', media='image/png',
                            document_type='xray_image').json()
    corrupt = {'_id': 'link_corrupto_' + uuid4().hex[:6], 'client_id': 'demo_alpha', 'clinic_id': 'clinic_alpha',
               'clinician_id': 'clinician_alpha', 'patient_id': 'patient_beta', 'state': 'active'}
    db.care_team_links.insert_one(corrupt)  # simula el error de datos
    try:
        alpha = headers['clinician.alpha']
        listed = {d['document_id'] for d in client.get('/api/v1/exam-documents', headers=alpha).json()}
        assert beta_doc['document_id'] not in listed
        assert all(d['patient_id'] != 'patient_beta' for d in client.get('/api/v1/exam-documents', headers=alpha).json())
        doc_url = '/api/v1/exam-documents/' + beta_doc['document_id']
        assert client.get(doc_url + '/file', headers=alpha).status_code == 404
        assert client.post(doc_url + '/range-review', headers=alpha).status_code == 404
        assert client.patch(doc_url + '/review', headers={**alpha, 'Idempotency-Key': uuid4().hex},
                            json={'action': 'confirm', 'expected_revision': 1, 'reason': ''}).status_code == 404
        assert client.get('/api/v1/patients/patient_beta', headers=alpha).status_code == 404
        assert 'patient_beta' not in [p['patient_id'] for p in client.get('/api/patients', headers=alpha).json()]
        assert staff_upload(setup, 'clinician.alpha', 'patient_beta', 'internal').status_code == 404
        # Control positivo: el clínico de la clínica dueña sí lo ve.
        beta_listed = {d['document_id'] for d in client.get('/api/v1/exam-documents', headers=headers['clinician.beta']).json()}
        assert beta_doc['document_id'] in beta_listed
    finally:
        db.care_team_links.delete_one({'_id': corrupt['_id']})
    # El documento de Beta no fue modificado por los intentos.
    stored = db.exam_documents.find_one({'document_id': beta_doc['document_id']})
    assert stored['status'] == 'received' and stored['revision'] == 1 and 'range_review' not in stored


# --- UI mínima: login demo de los 4 roles -------------------------------------------------

def test_demo_buttons_cover_four_roles_with_fixed_alpha_personas():
    uri = os.getenv('WELLQ_TEST_MONGO_URI', 'mongodb://127.0.0.1:27018')
    name = 'wellq_test_' + uuid4().hex
    demo_config = Settings(uri, name, 'test-secret-only-' + uuid4().hex, 'OnlySyntheticTesting!42', demo_role_access=True)
    try:
        with TestClient(create_app(demo_config)) as demo:
            for role in ('patient', 'clinician', 'admin', 'operator'):
                session = demo.post('/api/demo/session', json={'role': role})
                assert session.status_code == 200, (role, session.text)
                me = demo.get('/api/me', headers={'Authorization': 'Bearer ' + session.json()['access_token']}).json()
                assert me['role'] == role and me['client_id'] == 'demo_alpha'
            assert demo.post('/api/demo/session', json={'role': 'root'}).status_code == 422
            assert demo.post('/api/demo/session', json={'role': 'admin', 'client_id': 'demo_beta'}).status_code == 422
            page = demo.get('/').text
            for button in ('enter-patient', 'enter-clinician', 'enter-admin', 'enter-operator'):
                assert 'id="' + button + '"' in page
            assert demo.get('/static/staff.js').status_code == 200
    finally:
        MongoClient(uri).drop_database(name)


# --- Selector de clínicos para la asignación (admin) ---------------------------------------

def test_admin_lists_only_clinicians_of_own_clinic(setup):
    client, _, headers = setup
    alpha = client.get('/api/v1/clinicians', headers=headers['admin.alpha'])
    assert alpha.status_code == 200
    assert [c['clinician_id'] for c in alpha.json()['results']] == ['clinician_alpha']
    beta = client.get('/api/v1/clinicians', headers=headers['admin.beta']).json()['results']
    assert [c['clinician_id'] for c in beta] == ['clinician_beta']
    assert client.get('/api/v1/clinicians?client_id=demo_beta', headers=headers['admin.alpha']).status_code == 422
    for role in ['operator.alpha', 'clinician.alpha', 'patient.alpha']:
        assert client.get('/api/v1/clinicians', headers=headers[role]).status_code == 403, role


# --- Código de acceso temporal para pacientes registrados por el admin ------------------------

import re  # noqa: E402

CODE = re.compile(r'^[A-HJ-NP-Z2-9]{4}(-[A-HJ-NP-Z2-9]{4}){3}$')


def issue_code(setup, patient_id, role='admin.alpha'):
    client, _, headers = setup
    return client.post(f'/api/v1/patients/{patient_id}/access-code', headers=headers[role])


def code_login(setup, code):
    client, _, _ = setup
    return client.post('/api/session/access-code', json={'access_code': code})


def test_new_patient_logs_in_with_one_time_shown_code_and_uses_the_flow(setup):
    client, db, headers = setup
    pid = new_patient(setup, first_name='Nueva', last_name='Paciente').json()['patient_id']
    issued = issue_code(setup, pid)
    assert issued.status_code == 201, issued.text
    code = issued.json()['access_code']
    from datetime import datetime, timezone
    assert CODE.match(code) and datetime.fromisoformat(issued.json()['expires_at']) > datetime.now(timezone.utc)
    account = db.users.find_one({'subject.id': pid, 'client_id': 'demo_alpha'})
    assert account and account['roles'] == ['patient']
    assert code not in str(account) and code not in str(list(db.security_events.find({'target_id': pid})))

    login = code_login(setup, code.lower())  # se acepta en minúsculas
    assert login.status_code == 200
    patient = {'Authorization': 'Bearer ' + login.json()['access_token']}
    me = client.get('/api/me', headers=patient).json()
    assert me['role'] == 'patient' and me['client_id'] == 'demo_alpha'
    assert client.get('/api/v1/exam-documents', headers=patient).json() == []
    # Sin profesional asignado no puede subir; tras el vínculo sí, y el clínico lo recibe.
    upload = lambda: client.post('/api/v1/exam-documents', content=synthetic_pdf(), headers={
        **patient, 'Content-Type': 'application/pdf', 'X-File-Name': 'mi-examen.pdf', 'Idempotency-Key': uuid4().hex})
    assert upload().status_code == 409
    assert link(setup, pid).status_code == 201
    doc = upload()
    assert doc.status_code == 201
    seen = {d['document_id'] for d in client.get('/api/v1/exam-documents', headers=headers['clinician.alpha']).json()}
    assert doc.json()['document_id'] in seen


def test_reissuing_invalidates_previous_code_and_expired_code_fails(setup):
    _, db, _ = setup
    pid = new_patient(setup).json()['patient_id']
    first = issue_code(setup, pid).json()['access_code']
    second = issue_code(setup, pid).json()['access_code']
    assert first != second
    bad = code_login(setup, first)
    assert bad.status_code == 401 and bad.json()['detail'] == 'INVALID_ACCESS_CODE'
    assert code_login(setup, second).status_code == 200
    db.users.update_one({'subject.id': pid}, {'$set': {'access_code_expires_at': '2000-01-01T00:00:00+00:00'}})
    assert code_login(setup, second).status_code == 401
    assert db.users.count_documents({'subject.id': pid, 'client_id': 'demo_alpha'}) == 1


def test_access_code_respects_tenant_and_role(setup):
    beta_patient = new_patient(setup, role='admin.beta').json()['patient_id']
    response = issue_code(setup, beta_patient, role='admin.alpha')
    assert response.status_code == 404 and response.json()['detail'] == 'PATIENT_NOT_FOUND'
    for role in ['operator.alpha', 'clinician.alpha', 'patient.alpha']:
        assert issue_code(setup, 'patient_alpha', role=role).status_code == 403, role
    # Código de un paciente beta: entra a su propio tenant, nunca al del admin alpha.
    client, _, _ = setup
    code = issue_code(setup, beta_patient, role='admin.beta').json()['access_code']
    token = code_login(setup, code).json()['access_token']
    assert client.get('/api/me', headers={'Authorization': 'Bearer ' + token}).json()['client_id'] == 'demo_beta'


def test_access_code_for_seeded_patient_reuses_existing_account(setup):
    client, db, _ = setup
    code = issue_code(setup, 'patient_alpha').json()['access_code']
    assert db.users.count_documents({'subject.id': 'patient_alpha', 'client_id': 'demo_alpha'}) == 1
    token = code_login(setup, code).json()['access_token']
    me = client.get('/api/me', headers={'Authorization': 'Bearer ' + token}).json()
    assert me['email'] == 'patient.alpha@wellq.test'


def test_access_code_login_rejects_bad_input(setup):
    assert code_login(setup, 'AAAA-AAAA-AAAA-AAAA').status_code == 401
    client, _, _ = setup
    assert client.post('/api/session/access-code', json={'access_code': 'no-es-un-codigo'}).status_code == 422
    assert client.post('/api/session/access-code', json={'access_code': 'AAAA-AAAA-AAAA-AAAA',
                                                          'client_id': 'demo_beta'}).status_code == 422
