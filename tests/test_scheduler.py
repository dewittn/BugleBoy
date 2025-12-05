"""Tests for scheduler service."""

import json
import tempfile
from pathlib import Path


def test_scheduler_loads_schedule(app):
    """Test scheduler loads schedule from file."""
    with app.app_context():
        from app.services.scheduler import bugle_scheduler

        schedule = bugle_scheduler.get_schedule()
        assert len(schedule) == 2
        assert schedule[0]['name'] == 'Test Reveille'
        assert schedule[1]['name'] == 'Test Taps'


def test_scheduler_toggle(app):
    """Test scheduler enable/disable toggle."""
    with app.app_context():
        from app.services.scheduler import bugle_scheduler

        initial_state = bugle_scheduler.enabled

        bugle_scheduler.toggle()
        assert bugle_scheduler.enabled != initial_state

        bugle_scheduler.toggle()
        assert bugle_scheduler.enabled == initial_state


def test_scheduler_enable_disable(app):
    """Test explicit enable/disable methods."""
    with app.app_context():
        from app.services.scheduler import bugle_scheduler

        bugle_scheduler.disable()
        assert bugle_scheduler.enabled is False

        bugle_scheduler.enable()
        assert bugle_scheduler.enabled is True


def test_scheduler_get_schedule_files(app):
    """Test getting list of schedule files."""
    with app.app_context():
        from app.services.scheduler import bugle_scheduler

        files = bugle_scheduler.get_schedule_files()
        assert 'test.json' in files
