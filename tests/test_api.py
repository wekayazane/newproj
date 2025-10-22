import pytest
from fastapi.testclient import TestClient
from main import app
from app.database import Base, engine


@pytest.fixture(scope='module')
def client():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    with TestClient(app) as c:
        yield c


def test_signup_and_login(client):
    r = client.post('/signup', json={'username': 'alice', 'password': 'Secret123!'})
    assert r.status_code == 200
    r = client.post('/token', data={'username': 'alice', 'password': 'Secret123!'})
    assert r.status_code == 200
    data = r.json()
    assert 'access_token' in data


def test_item_crud(client):
    # signup and get token
    client.post('/signup', json={'username': 'bob', 'password': 'Bobpass1!'})
    r = client.post('/token', data={'username': 'bob', 'password': 'Bobpass1!'})
    token = r.json()['access_token']
    headers = {'Authorization': f'Bearer {token}'}
    # create item
    r = client.post('/items', json={'name': 'widget', 'description': 'x', 'price': 9.99, 'quantity': 10}, headers=headers)
    assert r.status_code == 200
    item = r.json()
    item_id = item['id']
    # read
    r = client.get(f'/items/{item_id}')
    assert r.status_code == 200
    # update
    r = client.put(f'/items/{item_id}', json={'name': 'widget2', 'description': 'y', 'price': 8.0, 'quantity': 5}, headers=headers)
    assert r.status_code == 200
    # delete
    r = client.delete(f'/items/{item_id}', headers=headers)
    assert r.status_code == 200
