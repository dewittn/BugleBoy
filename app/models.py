import hashlib
import json
import re
import shutil
import threading
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import List, Optional

from .storage import write_json

MINUTES_PER_DAY = 24 * 60
MAX_CALL_NAME_LENGTH = 40
TIME_PATTERN = re.compile(r'^\s*(\d{1,2}):(\d{2})\s*(AM|PM)\s*$', re.IGNORECASE)
SCHEDULE_NAME_PATTERN = re.compile(r'^[^\W_][\w -]{0,29}$')


class ScheduleError(ValueError):
    pass


class ScheduleNotFound(ScheduleError):
    pass


class ScheduleConflict(ScheduleError):
    pass


def parse_time(text: str) -> int:
    match = TIME_PATTERN.match(str(text))
    if not match:
        raise ScheduleError(f'{text} is not a time like 07:00 AM')
    hour, minute = int(match.group(1)), int(match.group(2))
    if not 1 <= hour <= 12 or minute > 59:
        raise ScheduleError(f'{text} is not a time like 07:00 AM')
    is_afternoon = match.group(3).upper() == 'PM'
    return (hour % 12 + (12 if is_afternoon else 0)) * 60 + minute


def format_time(minutes: int) -> str:
    hour, minute = divmod(minutes, 60)
    return f'{hour % 12 or 12:02d}:{minute:02d} {"PM" if hour >= 12 else "AM"}'


@dataclass
class ScheduleEntry:
    name: str
    time: str
    file: str

    @property
    def minutes(self) -> int:
        return parse_time(self.time)

    def to_dict(self):
        return asdict(self)

    def to_call(self):
        return {'name': self.name, 'minutes': self.minutes, 'sound': self.file}

    @classmethod
    def from_call(cls, call):
        if not isinstance(call, dict):
            raise ScheduleError('Each call needs a name, a time and a sound')
        name, minutes, sound = call.get('name'), call.get('minutes'), call.get('sound')
        if not isinstance(name, str) or not name.strip():
            raise ScheduleError('Every call needs a name')
        if len(name.strip()) > MAX_CALL_NAME_LENGTH:
            raise ScheduleError(f'{name.strip()[:MAX_CALL_NAME_LENGTH]}… is too long a name')
        if type(minutes) is not int or not 0 <= minutes < MINUTES_PER_DAY:
            raise ScheduleError(f'{name.strip()} needs a time')
        if not isinstance(sound, str):
            raise ScheduleError(f'{name.strip()} needs a sound')
        return cls(name=name.strip(), time=format_time(minutes), file=sound)


def check_no_clashes(entries: List[ScheduleEntry]):
    seen = {}
    for entry in entries:
        if entry.minutes in seen:
            raise ScheduleError(f'{seen[entry.minutes]} and {entry.name} are both at {entry.time}')
        seen[entry.minutes] = entry.name


class ScheduleManager:
    def __init__(self, schedule_dir: Path):
        self.schedule_dir = Path(schedule_dir)
        self.version = 0
        self._lock = threading.RLock()

    def seed_from(self, seed_dir: Path):
        if self.schedule_dir.exists():
            return
        partial_dir = self.schedule_dir.with_name(f'{self.schedule_dir.name}.partial')
        shutil.rmtree(str(partial_dir), ignore_errors=True)
        partial_dir.mkdir(parents=True)
        for path in Path(seed_dir).glob('*.json'):
            shutil.copy(str(path), str(partial_dir / path.name))
        partial_dir.rename(self.schedule_dir)

    def names(self) -> List[str]:
        return sorted((path.stem for path in self.schedule_dir.glob('*.json')), key=str.lower)

    def load_schedule(self, name: str) -> List[ScheduleEntry]:
        try:
            entries = [ScheduleEntry(**entry) for entry in json.loads(self._read(name).decode('utf-8'))]
            return sorted(entries, key=lambda entry: entry.minutes)
        except (TypeError, UnicodeDecodeError, json.JSONDecodeError) as error:
            raise ScheduleError(f'{name} could not be read: {error}')

    def revision(self, name: str) -> str:
        return hashlib.sha1(self._read(name)).hexdigest()

    def save_schedule(self, name: str, entries: List[ScheduleEntry], revision: Optional[str]) -> str:
        check_no_clashes(entries)
        with self._lock:
            self._check_revision(name, revision)
            ordered = sorted(entries, key=lambda entry: entry.minutes)
            write_json(self._path(name), [entry.to_dict() for entry in ordered])
            self.version += 1
            return self.revision(name)

    def delete_schedule(self, name: str):
        with self._lock:
            self._read(name)
            self._path(name).unlink()
            self.version += 1

    def names_using(self, sound: str) -> List[str]:
        return [name for name in self.names()
                if any(entry.file == sound for entry in self.load_schedule(name))]

    def _check_revision(self, name, revision):
        existing = next((known for known in self.names() if known.lower() == name.lower()), None)
        if existing is None and revision is None:
            return
        if existing is None:
            raise ScheduleConflict(f'{name} was deleted somewhere else')
        if revision is None:
            raise ScheduleConflict(f'There is already a schedule called {existing}')
        if self.revision(name) != revision:
            raise ScheduleConflict(f'{name} was changed somewhere else')

    def _path(self, name: str) -> Path:
        if not SCHEDULE_NAME_PATTERN.match(name):
            raise ScheduleError('Schedule names can use up to 30 letters, numbers, spaces and dashes')
        return self.schedule_dir / f'{name}.json'

    def _read(self, name: str) -> bytes:
        path = self._path(name)
        if not path.exists():
            raise ScheduleNotFound(f'There is no schedule called {name}')
        return path.read_bytes()
