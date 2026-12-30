import json
import math
import struct
import wave

import pytest

from app import create_app
from app.config import TestingConfig

REMOTE_ADDRESS = {'REMOTE_ADDR': '100.64.0.9'}
SAMPLE_RATE = 8000


def write_tone(path, seconds=1.0, amplitude=0.5):
    with wave.open(str(path), 'wb') as audio:
        audio.setnchannels(1)
        audio.setsampwidth(2)
        audio.setframerate(SAMPLE_RATE)
        samples = (int(amplitude * 32767 * math.sin(2 * math.pi * 440 * i / SAMPLE_RATE))
                   for i in range(int(seconds * SAMPLE_RATE)))
        audio.writeframes(b''.join(struct.pack('<h', sample) for sample in samples))
    return path


@pytest.fixture
def config(tmp_path):
    seeds = tmp_path / 'seeds'
    seeds.mkdir()
    (seeds / 'Test.json').write_text(json.dumps([
        {'name': 'Test Reveille', 'time': '07:00 AM', 'file': 'Reveille'},
        {'name': 'Test Taps', 'time': '10:00 PM', 'file': 'Taps'},
    ]))
    (seeds / 'Other.json').write_text(json.dumps([{'name': 'Swim', 'time': '11:00 AM', 'file': 'Assembly'}]))
    sounds = tmp_path / 'sounds'
    sounds.mkdir()

    class Config(TestingConfig):
        SEED_SCHEDULE_DIR = seeds
        SOUNDS_DIR = sounds
        DATA_DIR = tmp_path / 'data'
        DEFAULT_SCHEDULE = 'Test'
        SCHEDULER_ENABLED_ON_START = False
        ADMIN_USERNAME = 'admin'
        ADMIN_PASSWORD = 'bugle-password'

    return Config


@pytest.fixture
def app(config):
    from app.services.audio import audio_player
    from app.services.scheduler import bugle_scheduler

    yield create_app(config)
    bugle_scheduler.enable()
    audio_player.stop()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def tone(tmp_path):
    return write_tone(tmp_path / 'tone.wav')
