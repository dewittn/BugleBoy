import json
from datetime import datetime

import pytest

from app import create_app
from app.models import ScheduleError
from app.services import scheduler as scheduler_module
from app.services.scheduler import bugle_scheduler


@pytest.fixture
def played(app, monkeypatch):
    sounds = []
    monkeypatch.setattr(bugle_scheduler._audio_player, 'play', sounds.append)
    return sounds


@pytest.fixture
def at(monkeypatch):
    def check(hour, minute, second=0):
        class FrozenTime(datetime):
            @classmethod
            def now(cls, tz=None):
                return cls(2027, 7, 1, hour, minute, second)
        monkeypatch.setattr(scheduler_module, 'datetime', FrozenTime)
        bugle_scheduler._check_time()
    return check


def test_loads_the_default_schedule_first_time(app):
    assert bugle_scheduler.in_use == 'Test'
    assert [entry.name for entry in bugle_scheduler.get_schedule()] == ['Test Reveille', 'Test Taps']


def test_plays_a_call_once_in_its_minute(played, at):
    at(6, 59)
    at(7, 0, 0)
    at(7, 0, 1)
    assert played == ['Reveille']


def test_plays_a_call_even_when_the_first_second_is_missed(played, at):
    at(6, 59, 59)
    at(7, 0, 3)
    assert played == ['Reveille']


def test_plays_a_call_written_without_a_leading_zero(app, played, at):
    path = app.config['DATA_DIR'] / 'schedules' / 'Test.json'
    path.write_text(json.dumps([{'name': 'Early', 'time': '7:05 AM', 'file': 'Recall'}]))
    bugle_scheduler.reload()
    at(7, 5)
    assert played == ['Recall']


def test_stays_silent_when_off(played, at):
    bugle_scheduler.disable()
    at(7, 0)
    assert played == []


def test_keeps_running_when_a_sound_fails(app, monkeypatch, at):
    def fail(sound):
        raise RuntimeError('no speaker')
    monkeypatch.setattr(bugle_scheduler._audio_player, 'play', fail)
    at(7, 0)
    assert bugle_scheduler.last_checked == '07:00 AM'


def test_toggle_switches_both_ways(app):
    bugle_scheduler.toggle()
    assert bugle_scheduler.enabled is False
    bugle_scheduler.toggle()
    assert bugle_scheduler.enabled is True


def test_chosen_schedule_survives_a_restart(app, config):
    bugle_scheduler.use('Other')
    create_app(config)
    assert bugle_scheduler.in_use == 'Other'
    assert [entry.name for entry in bugle_scheduler.get_schedule()] == ['Swim']


def test_using_a_missing_schedule_keeps_the_current_one(app):
    with pytest.raises(ScheduleError):
        bugle_scheduler.use('Nope')
    assert bugle_scheduler.in_use == 'Test'


def test_unreadable_schedule_is_reported(app):
    (app.config['DATA_DIR'] / 'schedules' / 'Test.json').write_text('broken')
    bugle_scheduler.reload()
    assert 'could not be read' in bugle_scheduler.problem
    assert bugle_scheduler.get_schedule() == []


def test_start_checks_every_second(app):
    bugle_scheduler.start()
    try:
        assert bugle_scheduler._scheduler.get_job('bugle_check').trigger.interval.total_seconds() == 1
    finally:
        bugle_scheduler._scheduler.shutdown()
        bugle_scheduler._scheduler = scheduler_module.BackgroundScheduler()
