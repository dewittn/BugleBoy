import json
import shutil

import pytest

from app.services import analysis as analysis_module
from app.services.analysis import AudioError, analyse, convert
from app.services.sounds import SHIPPED_SOUNDS, sound_library

from .conftest import write_tone

pytestmark = pytest.mark.skipif(shutil.which('ffmpeg') is None, reason='needs ffmpeg')


@pytest.fixture
def recall(app):
    return write_tone(app.config['SOUNDS_DIR'] / 'Recall.mp3', seconds=2, amplitude=0.1)


def send(client, method, path, file, **fields):
    with open(str(file), 'rb') as upload:
        return client.open(path, method=method, data={'file': (upload, 'new.wav'), **fields})


def sounds(client):
    return client.get('/api/library').get_json()['sounds']


def test_analyse_measures_length_shape_and_level(tone):
    result = analyse(tone)
    assert result['duration'] == pytest.approx(1.0, abs=0.05)
    assert len(result['peaks']) == 96
    assert result['level'] == pytest.approx(-9.0, abs=0.3)


def test_analyse_refuses_other_files(tmp_path):
    path = tmp_path / 'notes.txt'
    path.write_text('hello')
    with pytest.raises(AudioError):
        analyse(path)


def test_playlists_cannot_reach_other_files(tmp_path, tone):
    playlist = tmp_path / 'upload'
    playlist.write_text(f"ffconcat version 1.0\nfile '{tone}'\n")
    with pytest.raises(AudioError):
        analyse(playlist)


def test_missing_ffmpeg_is_explained(monkeypatch, tone):
    def missing(*args, **options):
        raise FileNotFoundError
    monkeypatch.setattr(analysis_module.subprocess, 'run', missing)
    with pytest.raises(AudioError, match='not installed'):
        analyse(tone)


def test_convert_changes_the_volume(tmp_path, tone):
    convert(tone, tmp_path / 'quiet.mp3', gain_db=-10)
    assert analyse(tmp_path / 'quiet.mp3')['level'] == pytest.approx(-19.0, abs=0.7)


def test_replace_matches_volume_and_keeps_the_original(client, recall, tone):
    original = recall.read_bytes()
    before = sounds(client)['Recall']
    assert send(client, 'PUT', '/api/sounds/Recall', tone, matchVolume='true').status_code == 200
    after = sounds(client)['Recall']
    assert after['isReplaced'] is True
    assert after['duration'] == pytest.approx(1.0, abs=0.1)
    assert after['level'] == pytest.approx(before['level'], abs=1.0)
    assert recall.read_bytes() == original


def test_replacing_twice_then_restoring_leaves_no_files(app, client, recall, tone):
    folder = app.config['DATA_DIR'] / 'sounds'
    send(client, 'PUT', '/api/sounds/Recall', tone)
    send(client, 'PUT', '/api/sounds/Recall', tone)
    assert len(list(folder.iterdir())) == 1
    assert client.delete('/api/sounds/Recall').status_code == 200
    assert list(folder.iterdir()) == []
    assert sounds(client)['Recall']['duration'] == pytest.approx(2.0, abs=0.05)


def test_failed_replacement_keeps_the_current_sound(client, recall, tmp_path):
    bad = tmp_path / 'bad.mp3'
    bad.write_text('nope')
    assert send(client, 'PUT', '/api/sounds/Recall', bad).status_code == 400
    assert sounds(client)['Recall']['isReplaced'] is False


def test_added_sound_can_be_scheduled_played_and_removed(client, tone):
    assert send(client, 'POST', '/api/sounds', tone, name='Fire Drill').get_json()['key'] == 'Fire Drill'
    assert sounds(client)['Fire Drill']['isAdded'] is True
    assert client.post('/api/play/Fire Drill').status_code == 200
    drill = {'calls': [{'name': 'Drill', 'minutes': 600, 'sound': 'Fire Drill'}], 'revision': None}
    revision = client.put('/api/schedules/Drills', json=drill).get_json()['revision']
    assert 'Drills' in client.delete('/api/sounds/Fire Drill').get_json()['error']
    client.put('/api/schedules/Drills', json={'calls': [], 'revision': revision})
    assert client.delete('/api/sounds/Fire Drill').status_code == 200
    assert 'Fire Drill' not in sounds(client)


@pytest.mark.parametrize('name, status', [('first call', 409), ('Retreat', 409), ('../up', 400), ('', 400)])
def test_add_refuses_bad_names(client, tone, name, status):
    assert send(client, 'POST', '/api/sounds', tone, name=name).status_code == status


def test_upload_needs_a_file_and_a_known_sound(client, tone):
    assert client.put('/api/sounds/Recall').status_code == 400
    assert send(client, 'PUT', '/api/sounds/Kazoo', tone).status_code == 404
    assert client.delete('/api/sounds/Recall').status_code == 404


def test_audio_is_served_for_listening(client, recall):
    response = client.get('/api/sounds/Recall/audio')
    assert response.status_code == 200
    assert response.data == recall.read_bytes()
    assert client.get('/api/sounds/Taps/audio').status_code == 404
    assert client.get('/api/sounds/Kazoo/audio').status_code == 404


def test_retreat_reaches_the_touchscreen_once_it_is_used(client):
    assert sounds(client)['Retreat']['onTouchscreen'] is False
    revision = client.get('/api/library').get_json()['schedules']['Test']['revision']
    calls = [{'name': 'Flag', 'minutes': 1000, 'sound': 'Retreat'}]
    client.put('/api/schedules/Test', json={'calls': calls, 'revision': revision})
    assert sounds(client)['Retreat']['onTouchscreen'] is True


def test_missing_files_are_left_out_when_playing_for_real(app):
    sound_library._mock_mode = False
    write_tone(app.config['SOUNDS_DIR'] / 'Taps.mp3')
    assert sound_library.keys() == ['Taps']


def test_shipped_recordings_come_already_analysed():
    from app.config import BASE_DIR
    from hashlib import sha1
    known = json.loads((BASE_DIR / 'sounds' / 'analysis.json').read_text())
    for sound in SHIPPED_SOUNDS.values():
        assert sha1((BASE_DIR / 'sounds' / sound['file']).read_bytes()).hexdigest() in known
