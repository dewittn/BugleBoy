"""Tests for data models."""

import json
import tempfile
from pathlib import Path

from app.models import ScheduleManager, ScheduleEntry


def test_schedule_entry_creation():
    """Test creating a schedule entry."""
    entry = ScheduleEntry(name="Test", time="07:00 AM", file="Reveille")
    assert entry.name == "Test"
    assert entry.time == "07:00 AM"
    assert entry.file == "Reveille"


def test_schedule_entry_to_dict():
    """Test converting entry to dictionary."""
    entry = ScheduleEntry(name="Test", time="07:00 AM", file="Reveille")
    d = entry.to_dict()
    assert d == {"name": "Test", "time": "07:00 AM", "file": "Reveille"}


def test_schedule_manager_load():
    """Test loading schedule from file."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)

        # Create test schedule
        schedule_data = [
            {"name": "Morning", "time": "07:00 AM", "file": "Reveille"}
        ]
        with open(tmpdir / 'test.json', 'w') as f:
            json.dump(schedule_data, f)

        manager = ScheduleManager(tmpdir)
        entries = manager.load_schedule('test.json')

        assert len(entries) == 1
        assert entries[0].name == "Morning"


def test_schedule_manager_save():
    """Test saving schedule to file."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)

        manager = ScheduleManager(tmpdir)
        entries = [
            ScheduleEntry(name="Test1", time="07:00 AM", file="Reveille"),
            ScheduleEntry(name="Test2", time="10:00 PM", file="Taps")
        ]
        manager.save_schedule('new.json', entries)

        # Verify file was created
        with open(tmpdir / 'new.json', 'r') as f:
            data = json.load(f)

        assert len(data) == 2
        assert data[0]['name'] == "Test1"


def test_schedule_manager_add_entry():
    """Test adding entry to schedule."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)

        # Create empty schedule
        with open(tmpdir / 'test.json', 'w') as f:
            json.dump([], f)

        manager = ScheduleManager(tmpdir)
        entry = ScheduleEntry(name="New Entry", time="08:00 AM", file="Assembly")
        manager.add_entry('test.json', entry)

        entries = manager.load_schedule('test.json')
        assert len(entries) == 1
        assert entries[0].name == "New Entry"


def test_schedule_manager_delete_entry():
    """Test deleting entry from schedule."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)

        # Create schedule with entries
        schedule_data = [
            {"name": "Entry1", "time": "07:00 AM", "file": "Reveille"},
            {"name": "Entry2", "time": "10:00 PM", "file": "Taps"}
        ]
        with open(tmpdir / 'test.json', 'w') as f:
            json.dump(schedule_data, f)

        manager = ScheduleManager(tmpdir)
        manager.delete_entry('test.json', 0)

        entries = manager.load_schedule('test.json')
        assert len(entries) == 1
        assert entries[0].name == "Entry2"


def test_schedule_manager_get_files():
    """Test getting list of schedule files."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)

        # Create some files
        (tmpdir / 'schedule1.json').touch()
        (tmpdir / 'schedule2.json').touch()
        (tmpdir / 'not_json.txt').touch()

        manager = ScheduleManager(tmpdir)
        files = manager.get_schedule_files()

        assert len(files) == 2
        assert 'schedule1.json' in files
        assert 'schedule2.json' in files
        assert 'not_json.txt' not in files
