import sys
from types import SimpleNamespace

import pytest

from app.services import audio as audio_module
from app.services.audio import AudioPlayer, output_options

STATES = SimpleNamespace(Playing='playing', Ended='ended', Stopped='stopped', Error='error')


class FakeLibrary:
    def keys(self):
        return ['Taps']

    def path(self, key):
        return f'/sounds/{key}.mp3'

    def analysis(self, key):
        return {'duration': 60.0}


class FakeVlcPlayer:
    def __init__(self, result=0):
        self.result = result
        self.state = STATES.Playing
        self.media = None

    def set_media(self, media):
        self.media = media

    def play(self):
        return self.result

    def stop(self):
        self.state = STATES.Stopped

    def get_state(self):
        return self.state


@pytest.fixture
def player():
    player = AudioPlayer()
    player.init_app(SimpleNamespace(config={'MOCK_AUDIO': True}), FakeLibrary())
    return player


@pytest.fixture
def vlc_player(player):
    player._mock_mode = False
    player._vlc = SimpleNamespace(State=STATES)
    player._instance = SimpleNamespace(media_new=lambda path: path)
    player._player = FakeVlcPlayer()
    return player


@pytest.mark.parametrize('device, options', [
    ('', []),
    ('plughw:CARD=Headphones,DEV=0', ['--aout=alsa', '--alsa-audio-device=plughw:CARD=Headphones,DEV=0']),
])
def test_vlc_is_sent_to_the_configured_device(monkeypatch, device, options):
    given = []
    fake_instance = SimpleNamespace(media_player_new=FakeVlcPlayer)
    fake_vlc = SimpleNamespace(State=STATES, Instance=lambda *args: given.extend(args) or fake_instance)
    monkeypatch.setitem(sys.modules, 'vlc', fake_vlc)
    AudioPlayer().init_app(SimpleNamespace(config={'MOCK_AUDIO': False, 'AUDIO_DEVICE': device}), FakeLibrary())
    assert given == options == output_options(device)


def test_mock_playback_ends_after_the_sound(player, monkeypatch):
    clock = SimpleNamespace(now=100.0)
    monkeypatch.setattr(audio_module.time, 'monotonic', lambda: clock.now)
    player.play('Taps')
    clock.now += 10
    assert player.now_playing() == {'sound': 'Taps', 'elapsed': 10.0, 'duration': 60.0}
    clock.now += 51
    assert player.now_playing() is None


def test_unknown_sound_is_refused(player):
    with pytest.raises(ValueError):
        player.play('Kazoo')


def test_vlc_plays_the_file_until_stopped(vlc_player):
    vlc_player.play('Taps')
    assert vlc_player._player.media == '/sounds/Taps.mp3'
    assert vlc_player.now_playing()['sound'] == 'Taps'
    vlc_player.stop()
    assert vlc_player.now_playing() is None


@pytest.mark.parametrize('state', [STATES.Ended, STATES.Error])
def test_vlc_finishing_or_failing_clears_the_sound(vlc_player, state):
    vlc_player.play('Taps')
    vlc_player._player.state = state
    assert vlc_player.now_playing() is None


def test_vlc_refusing_to_start_is_an_error(vlc_player):
    vlc_player._player.result = -1
    with pytest.raises(RuntimeError):
        vlc_player.play('Taps')
    assert vlc_player.now_playing() is None
