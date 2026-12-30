import pytest

from app.settings import SettingsStore
from app.storage import read_json, write_json


def test_read_json_returns_the_default_when_missing(tmp_path):
    assert read_json(tmp_path / 'none.json', {'a': 1}) == {'a': 1}


def test_write_json_leaves_the_old_file_when_it_fails(tmp_path):
    path = tmp_path / 'data.json'
    write_json(path, {'a': 1})
    with pytest.raises(TypeError):
        write_json(path, {'a': object()})
    assert read_json(path, None) == {'a': 1}
    assert [item.name for item in tmp_path.iterdir()] == ['data.json']


def test_settings_survive_a_restart(tmp_path):
    settings = SettingsStore(tmp_path / 'settings.json')
    settings.in_use = '2023'
    settings.set_sound('Recall', {'file': 'recall.mp3'})
    settings.set_sound('Taps', {'file': 'taps.mp3'})
    settings.remove_sound('Taps')
    reopened = SettingsStore(tmp_path / 'settings.json')
    assert reopened.in_use == '2023'
    assert reopened.sounds == {'Recall': {'file': 'recall.mp3'}}
