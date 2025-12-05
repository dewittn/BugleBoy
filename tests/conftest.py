"""Pytest fixtures for BugleBoy tests."""

import pytest
import tempfile
import json
from pathlib import Path

# Set environment before importing app
import os
os.environ['MOCK_AUDIO'] = 'true'
os.environ['FLASK_ENV'] = 'testing'

from app import create_app
from app.config import TestingConfig


@pytest.fixture
def app():
    """Create application for testing."""
    # Create temporary directories for schedules and sounds
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        schedules_dir = tmpdir / 'schedules'
        schedules_dir.mkdir()

        # Create a test schedule
        test_schedule = [
            {"name": "Test Reveille", "time": "07:00 AM", "file": "Reveille"},
            {"name": "Test Taps", "time": "10:00 PM", "file": "Taps"}
        ]
        with open(schedules_dir / 'test.json', 'w') as f:
            json.dump(test_schedule, f)

        # Create test config
        class TestConfig(TestingConfig):
            SCHEDULE_DIR = schedules_dir
            SOUNDS_DIR = tmpdir
            DEFAULT_SCHEDULE = 'test.json'
            SCHEDULER_ENABLED_ON_START = False

        app = create_app(TestConfig)
        app.config['TESTING'] = True

        yield app


@pytest.fixture
def client(app):
    """Create test client."""
    return app.test_client()


@pytest.fixture
def runner(app):
    """Create test CLI runner."""
    return app.test_cli_runner()
