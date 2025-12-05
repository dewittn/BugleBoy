"""Tests for API endpoints."""

import json


def test_status_endpoint(client):
    """Test /api/status returns expected data."""
    response = client.get('/api/status')
    assert response.status_code == 200

    data = json.loads(response.data)
    assert 'time' in data
    assert 'enabled' in data
    assert 'schedule' in data
    assert 'sounds' in data
    assert 'last_checked' in data


def test_toggle_endpoint(client):
    """Test /api/toggle toggles enabled state."""
    # Get initial state
    response = client.get('/api/status')
    initial_state = json.loads(response.data)['enabled']

    # Toggle
    response = client.post('/api/toggle')
    assert response.status_code == 200

    data = json.loads(response.data)
    assert data['enabled'] != initial_state

    # Toggle back
    response = client.post('/api/toggle')
    data = json.loads(response.data)
    assert data['enabled'] == initial_state


def test_play_endpoint_unknown_sound(client):
    """Test /api/play returns error for unknown sound."""
    response = client.post('/api/play/UnknownSound')
    assert response.status_code == 400

    data = json.loads(response.data)
    assert data['success'] is False


def test_system_restart_mock(client):
    """Test /api/system/restart in mock mode."""
    response = client.post('/api/system/restart')
    assert response.status_code == 200

    data = json.loads(response.data)
    assert data['success'] is True
    assert 'MOCK' in data['message']


def test_system_shutdown_mock(client):
    """Test /api/system/shutdown in mock mode."""
    response = client.post('/api/system/shutdown')
    assert response.status_code == 200

    data = json.loads(response.data)
    assert data['success'] is True
    assert 'MOCK' in data['message']


def test_main_page_loads(client):
    """Test main page loads successfully."""
    response = client.get('/')
    assert response.status_code == 200
    assert b'BugleBoy' in response.data
