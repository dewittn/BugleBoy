import json
import re
from pathlib import Path

import pytest

from app import create_app
from app.settings import DEFAULT_THEME, THEMES, SettingsStore

from .conftest import REMOTE_ADDRESS

STATIC = Path(__file__).parent.parent / 'app' / 'static'


def test_a_new_install_uses_the_default_theme(client):
    assert client.get('/api/status').get_json()['theme'] == DEFAULT_THEME


@pytest.mark.parametrize('path', ['/', '/advanced'])
def test_both_pages_load_in_the_chosen_theme(client, path):
    assert client.put('/api/theme', json={'theme': 'classic'}).get_json()['theme'] == 'classic'
    assert b'<html lang="en" data-theme="classic">' in client.get(path).data


def test_the_theme_survives_a_restart(client, config):
    client.put('/api/theme', json={'theme': 'ymca'})
    assert create_app(config).test_client().get('/api/status').get_json()['theme'] == 'ymca'


@pytest.mark.parametrize('body', [{'theme': 'plaid'}, {'theme': None}, {'theme': ['classic']}, {}, ['classic']])
def test_unknown_themes_are_refused(client, body):
    response = client.put('/api/theme', json=body)
    assert response.status_code == 400
    assert 'no theme' in response.get_json()['error']
    assert client.get('/api/status').get_json()['theme'] == DEFAULT_THEME


def test_changing_the_theme_does_not_reload_schedules(client):
    before = client.get('/api/status').get_json()['version']
    assert client.put('/api/theme', json={'theme': 'classic'}).get_json()['version'] == before


def test_other_settings_still_reload_open_screens(tmp_path):
    settings = SettingsStore(tmp_path / 'settings.json')
    settings.in_use = '2023'
    settings.set_sound('Taps', {'file': 'taps.mp3'})
    settings.remove_sound('Taps')
    assert settings.version == 3


def test_changing_the_theme_needs_the_password_remotely(client):
    assert client.put('/api/theme', json={'theme': 'classic'}, environ_base=REMOTE_ADDRESS).status_code == 401


def test_a_theme_the_app_no_longer_has_falls_back_to_the_default(tmp_path):
    path = tmp_path / 'settings.json'
    path.write_text(json.dumps({'theme': 'plaid', 'inUse': '2023'}))
    settings = SettingsStore(path)
    assert settings.theme == DEFAULT_THEME
    assert settings.in_use == '2023'


def test_the_screens_have_colors_for_every_theme():
    script = (STATIC / 'js' / 'themes.js').read_text()
    assert tuple(re.findall(r"^  (\w+): \{\n    label:", script, re.MULTILINE)) == THEMES
    styled = set(re.findall(r'^:root\[data-theme="(\w+)"\]', (STATIC / 'css' / 'themes.css').read_text(), re.MULTILINE))
    assert styled == set(THEMES) - {DEFAULT_THEME}
