import uuid
from decimal import Decimal

from fastapi.testclient import TestClient

from app.main import app

BASE = '/api/studen'


def _payload(**overrides):
    data = {'name': f'Student {uuid.uuid4().hex[:8]}', 'age': 20, 'gpa': '3.5000'}
    data.update(overrides)
    return data


def test_crud_roundtrip():
    with TestClient(app) as client:
        created_id = None
        try:
            payload = _payload(name='  Alice  ')
            response = client.post(BASE, json=payload)
            assert response.status_code == 201, response.text
            body = response.json()
            created_id = body['id']
            assert isinstance(created_id, int)
            assert body['name'] == 'Alice'
            assert body['age'] == 20
            assert Decimal(str(body['gpa'])) == Decimal('3.5')

            response = client.get(f'{BASE}/{created_id}')
            assert response.status_code == 200
            assert response.json()['id'] == created_id

            response = client.get(BASE)
            assert response.status_code == 200
            assert any(item['id'] == created_id for item in response.json())

            update = {'name': 'Alice Updated', 'age': 21, 'gpa': '3.9876'}
            response = client.put(f'{BASE}/{created_id}', json=update)
            assert response.status_code == 200, response.text
            body = response.json()
            assert body['id'] == created_id
            assert body['name'] == 'Alice Updated'
            assert body['age'] == 21
            assert Decimal(str(body['gpa'])) == Decimal('3.9876')

            response = client.delete(f'{BASE}/{created_id}')
            assert response.status_code == 204
            assert response.content == b''
            deleted_id = created_id
            created_id = None

            assert client.get(f'{BASE}/{deleted_id}').status_code == 404
            assert client.delete(f'{BASE}/{deleted_id}').status_code == 404
            assert client.put(f'{BASE}/{deleted_id}', json=update).status_code == 404
        finally:
            if created_id is not None:
                client.delete(f'{BASE}/{created_id}')


def test_not_found():
    with TestClient(app) as client:
        assert client.get(f'{BASE}/999999999').status_code == 404
        assert client.get(f'{BASE}/99999999999999').status_code == 404


def test_validation_errors():
    with TestClient(app) as client:
        invalid_payloads = [
            {'age': 20, 'gpa': '3.5'},
            _payload(name=None),
            _payload(name='   '),
            _payload(name='x' * 256),
            _payload(age=None),
            _payload(age='abc'),
            _payload(age=3000000000),
            _payload(gpa=None),
            _payload(gpa='1.23456'),
            _payload(gpa='12345678901234567.0'),
            _payload(extra='not allowed'),
        ]
        for payload in invalid_payloads:
            response = client.post(BASE, json=payload)
            assert response.status_code == 422, (payload, response.text)


def test_put_requires_full_payload():
    with TestClient(app) as client:
        response = client.post(BASE, json=_payload())
        assert response.status_code == 201
        record_id = response.json()['id']
        try:
            response = client.put(f'{BASE}/{record_id}', json={'name': 'Only name'})
            assert response.status_code == 422
        finally:
            assert client.delete(f'{BASE}/{record_id}').status_code == 204
