import os
from pathlib import Path


class Config:
    """Base configuration."""
    SECRET_KEY = os.environ.get('SECRET_KEY', 'bugleboy-secret-key-change-in-production')

    # Paths
    BASE_DIR = Path(__file__).parent.parent
    SCHEDULE_DIR = BASE_DIR / 'schedules'
    SOUNDS_DIR = BASE_DIR  # MP3 files are in root directory

    # Default schedule file
    DEFAULT_SCHEDULE = os.environ.get('DEFAULT_SCHEDULE', 'defualt.json')

    # Admin credentials
    BASIC_AUTH_USERNAME = os.environ.get('ADMIN_USERNAME', 'admin')
    BASIC_AUTH_PASSWORD = os.environ.get('ADMIN_PASSWORD', 'bugleboy')
    BASIC_AUTH_FORCE = False  # Only protect specific routes

    # Audio settings
    MOCK_AUDIO = os.environ.get('MOCK_AUDIO', 'false').lower() == 'true'

    # Scheduler settings
    SCHEDULER_ENABLED_ON_START = True


class DevelopmentConfig(Config):
    """Development configuration."""
    DEBUG = True
    MOCK_AUDIO = os.environ.get('MOCK_AUDIO', 'true').lower() == 'true'


class ProductionConfig(Config):
    """Production configuration for Raspberry Pi."""
    DEBUG = False
    MOCK_AUDIO = False


class TestingConfig(Config):
    """Testing configuration."""
    TESTING = True
    MOCK_AUDIO = True


config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}


def get_config():
    """Get configuration based on environment."""
    env = os.environ.get('FLASK_ENV', 'development')
    return config.get(env, config['default'])
