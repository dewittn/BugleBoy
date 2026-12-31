import os
from pathlib import Path

BASE_DIR = Path(__file__).parent.parent
MEGABYTE = 1024 * 1024


class Config:
    SEED_SCHEDULE_DIR = BASE_DIR / 'schedules'
    SOUNDS_DIR = BASE_DIR / 'sounds'
    DATA_DIR = Path(os.environ.get('DATA_DIR', BASE_DIR / 'data'))

    DEFAULT_SCHEDULE = os.environ.get('DEFAULT_SCHEDULE', 'Default')

    ADMIN_USERNAME = os.environ.get('ADMIN_USERNAME', 'admin')
    ADMIN_PASSWORD = os.environ.get('ADMIN_PASSWORD', '')

    MOCK_AUDIO = os.environ.get('MOCK_AUDIO', 'false').lower() == 'true'
    AUDIO_DEVICE = os.environ.get('AUDIO_DEVICE', '')
    SCHEDULER_ENABLED_ON_START = True
    MAX_CONTENT_LENGTH = 50 * MEGABYTE
    JSON_SORT_KEYS = False


class DevelopmentConfig(Config):
    DEBUG = True
    MOCK_AUDIO = os.environ.get('MOCK_AUDIO', 'true').lower() == 'true'


class ProductionConfig(Config):
    DEBUG = False
    MOCK_AUDIO = False


class TestingConfig(Config):
    TESTING = True
    MOCK_AUDIO = True


config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}


def get_config():
    env = os.environ.get('FLASK_ENV', 'development')
    return config.get(env, config['default'])
