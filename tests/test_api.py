import subprocess

import pytest

from app.routes import api as api_module


def test_status_describes_the_camp(client):
    status = client.get('/api/status').get_json()
    assert status['inUse'] == 'Test'
    assert status['enabled'] is True
    assert status['playing'] is None
    assert status['problem'] is None
    assert 0 <= status['seconds'] < 86400


def test_toggle_flips_or_sets_the_switch(client):
    assert client.post('/api/toggle').get_json()['enabled'] is False
    assert client.post('/api/toggle', json={'enabled': False}).get_json()['enabled'] is False
    assert client.post('/api/toggle', json={'enabled': True}).get_json()['enabled'] is True


def test_play_and_stop(client, monkeypatch):
    from app.services.sounds import sound_library
    monkeypatch.setattr(sound_library, 'analysis', lambda key: {'duration': 60, 'peaks': [], 'level': -20})
    assert client.post('/api/play/Taps').get_json()['playing']['sound'] == 'Taps'
    assert client.post('/api/stop').get_json()['playing'] is None


def test_play_unknown_sound(client):
    response = client.post('/api/play/Kazoo')
    assert response.status_code == 400
    assert 'Kazoo' in response.get_json()['error']


def test_play_failure_hides_the_details(client, monkeypatch):
    from app.services.audio import audio_player

    def fail(name):
        raise RuntimeError('secret path')
    monkeypatch.setattr(audio_player, 'play', fail)
    response = client.post('/api/play/Taps')
    assert response.status_code == 500
    assert 'secret' not in response.get_json()['error']


@pytest.mark.parametrize('action', ['restart', 'shutdown'])
def test_system_actions_are_mocked(client, action):
    assert 'MOCK' in client.post(f'/api/system/{action}').get_json()['message']


def test_unknown_system_action(client):
    assert client.post('/api/system/explode').status_code == 404


@pytest.mark.parametrize('returncode, status', [(0, 200), (1, 500)])
def test_system_action_reports_the_result(app, client, monkeypatch, returncode, status):
    commands = []

    def run(command, **options):
        commands.append(command)
        return subprocess.CompletedProcess(command, returncode, b'', b'denied')
    app.config['MOCK_AUDIO'] = False
    monkeypatch.setattr(api_module.subprocess, 'run', run)
    assert client.post('/api/system/restart').status_code == status
    assert commands == [['sudo', '-n', '/sbin/reboot']]


@pytest.mark.parametrize('path', ['/', '/advanced'])
def test_pages_load(client, path):
    response = client.get(path)
    assert response.status_code == 200
    assert b'BugleBoy' in response.data


def test_page_knows_whether_it_is_the_touchscreen(client):
    assert b'data-touchscreen="true"' in client.get('/').data
