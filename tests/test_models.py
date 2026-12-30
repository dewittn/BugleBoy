import json

import pytest

from app.models import (ScheduleConflict, ScheduleEntry, ScheduleError, ScheduleManager, ScheduleNotFound,
                        format_time, parse_time)


@pytest.fixture
def manager(tmp_path):
    folder = tmp_path / 'schedules'
    folder.mkdir()
    return ScheduleManager(folder)


def entry(name='Reveille', time='07:00 AM', file='Reveille'):
    return ScheduleEntry(name=name, time=time, file=file)


@pytest.mark.parametrize('text, minutes', [
    ('07:00 AM', 420), ('7:00 AM', 420), ('7:00pm', 1140), ('12:00 AM', 0), ('12:30 PM', 750),
])
def test_parse_time_accepts_any_padding(text, minutes):
    assert parse_time(text) == minutes


@pytest.mark.parametrize('text', ['', '7 AM', '13:00 PM', '00:10 AM', '07:60 AM', None])
def test_parse_time_rejects_bad_times(text):
    with pytest.raises(ScheduleError):
        parse_time(text)


@pytest.mark.parametrize('minutes, text', [(0, '12:00 AM'), (420, '07:00 AM'), (720, '12:00 PM'), (1439, '11:59 PM')])
def test_format_time_matches_the_schedule_files(minutes, text):
    assert format_time(minutes) == text


def test_entry_round_trips_through_a_call():
    call = {'name': 'Swim', 'minutes': 660, 'sound': 'Assembly'}
    assert ScheduleEntry.from_call(call).to_dict() == {'name': 'Swim', 'time': '11:00 AM', 'file': 'Assembly'}
    assert ScheduleEntry.from_call(call).to_call() == call


@pytest.mark.parametrize('call', [
    'Swim',
    {'name': ' ', 'minutes': 1, 'sound': 'Taps'},
    {'name': 'x' * 41, 'minutes': 1, 'sound': 'Taps'},
    {'name': 'Swim', 'minutes': 1440, 'sound': 'Taps'},
    {'name': 'Swim', 'minutes': True, 'sound': 'Taps'},
    {'name': 'Swim', 'minutes': 1, 'sound': None},
])
def test_from_call_rejects_incomplete_calls(call):
    with pytest.raises(ScheduleError):
        ScheduleEntry.from_call(call)


def test_save_sorts_by_time_and_loads_back(manager):
    manager.save_schedule('Camp', [entry('Taps', '10:00 PM', 'Taps'), entry()], None)
    assert [saved.name for saved in manager.load_schedule('Camp')] == ['Reveille', 'Taps']


def test_save_keeps_the_original_file_format(manager):
    manager.save_schedule('Camp', [entry()], None)
    saved = json.loads((manager.schedule_dir / 'Camp.json').read_text())
    assert saved == [{'name': 'Reveille', 'time': '07:00 AM', 'file': 'Reveille'}]


def test_save_refuses_two_calls_at_once(manager):
    with pytest.raises(ScheduleError, match='Reveille and Flag are both at 7:00 AM'):
        manager.save_schedule('Camp', [entry(), entry('Flag', '7:00 AM')], None)
    assert manager.names() == []


def test_save_refuses_a_stale_revision(manager):
    first = manager.save_schedule('Camp', [entry()], None)
    second = manager.save_schedule('Camp', [entry(time='07:10 AM')], first)
    assert second != first
    with pytest.raises(ScheduleConflict):
        manager.save_schedule('Camp', [entry(time='07:20 AM')], first)


def test_save_refuses_to_replace_an_existing_schedule_as_new(manager):
    manager.save_schedule('Camp', [entry()], None)
    with pytest.raises(ScheduleConflict):
        manager.save_schedule('camp', [], None)


def test_save_reports_a_schedule_deleted_elsewhere(manager):
    revision = manager.save_schedule('Camp', [entry()], None)
    manager.delete_schedule('Camp')
    with pytest.raises(ScheduleConflict):
        manager.save_schedule('Camp', [entry()], revision)


@pytest.mark.parametrize('name', ['../secrets', 'a/b', '', '.hidden', 'x' * 31])
def test_names_cannot_leave_the_schedule_folder(manager, name):
    with pytest.raises(ScheduleError):
        manager.save_schedule(name, [], None)


def test_missing_schedule_is_reported(manager):
    with pytest.raises(ScheduleNotFound):
        manager.load_schedule('Nope')


@pytest.mark.parametrize('content', ['not json', '[{"name": "x"}]', '[{"name": "x", "time": "soon", "file": "Taps"}]'])
def test_unreadable_schedule_is_an_error(manager, content):
    (manager.schedule_dir / 'Broken.json').write_text(content)
    with pytest.raises(ScheduleError):
        manager.load_schedule('Broken')


def test_names_using_finds_schedules_with_a_sound(manager):
    manager.save_schedule('Camp', [entry()], None)
    manager.save_schedule('Quiet', [], None)
    assert manager.names_using('Reveille') == ['Camp']


def test_seed_copies_once_and_never_overwrites(tmp_path):
    seeds = tmp_path / 'seeds'
    seeds.mkdir()
    (seeds / 'Camp.json').write_text('[]')
    manager = ScheduleManager(tmp_path / 'data' / 'schedules')
    manager.seed_from(seeds)
    manager.save_schedule('Camp', [entry()], manager.revision('Camp'))
    manager.seed_from(seeds)
    assert len(manager.load_schedule('Camp')) == 1
