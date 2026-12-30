import pytest

from app import create_app

from .conftest import REMOTE_ADDRESS

GOOD_LOGIN = ('admin', 'bugle-password')


def basic(username, password):
    from base64 import b64encode
    return {'Authorization': 'Basic ' + b64encode(f'{username}:{password}'.encode()).decode()}


def test_touchscreen_needs_no_password(client):
    assert client.get('/').status_code == 200


@pytest.mark.parametrize('path', ['/', '/advanced', '/api/status', '/api/library', '/static/js/api.js'])
def test_remote_visitors_need_the_password(client, path):
    response = client.get(path, environ_base=REMOTE_ADDRESS)
    assert response.status_code == 401
    assert 'Basic' in response.headers['WWW-Authenticate']


def test_remote_visitors_get_in_with_the_password(client):
    assert client.get('/advanced', environ_base=REMOTE_ADDRESS, headers=basic(*GOOD_LOGIN)).status_code == 200


@pytest.mark.parametrize('login', [('admin', 'wrong'), ('nelson', 'bugle-password'), ('admin', '')])
def test_wrong_logins_are_refused(client, login):
    assert client.get('/', environ_base=REMOTE_ADDRESS, headers=basic(*login)).status_code == 401


def test_remote_access_is_closed_without_a_password_set(config):
    config.ADMIN_PASSWORD = ''
    client = create_app(config).test_client()
    assert client.get('/').status_code == 200
    assert client.get('/', environ_base=REMOTE_ADDRESS, headers=basic('admin', '')).status_code == 403


@pytest.mark.parametrize('headers', [{'X-Forwarded-For': '100.64.0.9'}, {'Host': 'bugle-boy'}])
def test_forwarded_requests_do_not_count_as_the_touchscreen(client, headers):
    assert client.get('/', headers=headers).status_code == 401


def test_other_sites_cannot_send_commands(client):
    assert client.post('/api/toggle', headers={'Origin': 'http://evil.example'}).status_code == 403
    assert client.post('/api/toggle', headers={'Origin': 'http://localhost'}).status_code == 200
