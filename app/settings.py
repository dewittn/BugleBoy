import threading
from pathlib import Path

from .storage import read_json, write_json


class SettingsStore:
    def __init__(self, path: Path):
        self.path = Path(path)
        self.version = 0
        self._lock = threading.RLock()
        self._data = read_json(self.path, {})

    @property
    def in_use(self):
        return self._data.get('inUse')

    @in_use.setter
    def in_use(self, name):
        self._update(inUse=name)

    @property
    def sounds(self):
        return dict(self._data.get('sounds', {}))

    def set_sound(self, key, record):
        with self._lock:
            self._update(sounds={**self.sounds, key: record})

    def remove_sound(self, key):
        with self._lock:
            self._update(sounds={k: v for k, v in self.sounds.items() if k != key})

    def _update(self, **changes):
        with self._lock:
            data = {**self._data, **changes}
            write_json(self.path, data)
            self._data = data
            self.version += 1
