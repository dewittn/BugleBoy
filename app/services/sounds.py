import logging
import re
import secrets
import threading
from pathlib import Path

from .analysis import AnalysisCache, AudioError, analyse, convert

logger = logging.getLogger('bugleboy')

SHIPPED_SOUNDS = {
    'Reveille': {'label': 'Reveille', 'file': 'Reveille.mp3'},
    'FirstCall': {'label': 'First Call', 'file': 'FirstCall.mp3'},
    'Assembly': {'label': 'Assembly', 'file': 'Assembly.mp3'},
    'Recall': {'label': 'Recall', 'file': 'Recall.mp3'},
    'MessCall': {'label': 'Mess Call', 'file': 'MessCall.mp3'},
    'Quarters': {'label': 'Quarters', 'file': 'CallToQuarters.mp3'},
    'Taps': {'label': 'Taps', 'file': 'Taps.mp3'},
    'Retreat': {'label': 'Retreat', 'file': 'Retreat.mp3', 'only_when_used': True},
}
SOUND_NAME_PATTERN = re.compile(r'^[^\W_][\w -]{0,29}$')


class SoundNotFound(AudioError):
    pass


class SoundInUse(AudioError):
    pass


class SoundLibrary:
    def __init__(self):
        self._settings = None
        self._shipped_dir = None
        self._custom_dir = None
        self._cache = None
        self._mock_mode = False
        self._lock = threading.RLock()

    def init_app(self, app, settings):
        self._settings = settings
        self._shipped_dir = Path(app.config['SOUNDS_DIR'])
        self._custom_dir = Path(app.config['DATA_DIR']) / 'sounds'
        self._cache = AnalysisCache(Path(app.config['DATA_DIR']) / 'analysis.json',
                                    self._shipped_dir / 'analysis.json')
        self._mock_mode = app.config['MOCK_AUDIO']
        self._report_missing_files()

    def keys(self):
        candidates = [*SHIPPED_SOUNDS, *(key for key in self._settings.sounds if key not in SHIPPED_SOUNDS)]
        return [key for key in candidates if self._mock_mode or self.path(key).exists()]

    def path(self, key, original=False):
        custom = self._settings.sounds.get(key)
        if custom and not original:
            return self._custom_dir / custom['file']
        if key not in SHIPPED_SOUNDS:
            raise SoundNotFound(f'There is no sound called {key}')
        return self._shipped_dir / SHIPPED_SOUNDS[key]['file']

    def label(self, key):
        return SHIPPED_SOUNDS[key]['label'] if key in SHIPPED_SOUNDS else key

    def analysis(self, key):
        return self._cache.get(self.path(key))

    def describe(self, used_sounds):
        custom = self._settings.sounds
        return {key: {
            'label': self.label(key),
            'file': self.path(key).name,
            'isReplaced': key in custom and key in SHIPPED_SOUNDS,
            'isAdded': key not in SHIPPED_SOUNDS,
            'onTouchscreen': key in used_sounds or not SHIPPED_SOUNDS.get(key, {}).get('only_when_used', False),
            **self.analysis(key),
        } for key in self.keys()}

    def replace(self, key, upload, match_volume):
        with self._lock:
            gain = self._matching_gain(key, upload) if match_volume else 0.0
            self._store(key, upload, gain)

    def add(self, name, upload):
        name = name.strip()
        if not SOUND_NAME_PATTERN.match(name):
            raise AudioError('Sound names can use up to 30 letters, numbers, spaces and dashes')
        with self._lock:
            keys = [*SHIPPED_SOUNDS, *self._settings.sounds]
            taken = {text.lower() for key in keys for text in (key, self.label(key))}
            if name.lower() in taken:
                raise SoundInUse(f'There is already a sound called {name}')
            self._store(name, upload, 0.0)
        return name

    def remove_custom(self, key, used_by):
        with self._lock:
            custom = self._settings.sounds.get(key)
            if not custom:
                raise SoundNotFound(f'{self.label(key)} has no file to remove')
            if key not in SHIPPED_SOUNDS and used_by:
                raise SoundInUse(f'{key} is still used in {", ".join(used_by)}')
            self._settings.remove_sound(key)
            self._delete_file(custom)

    def _matching_gain(self, key, upload):
        current = self.analysis(key)['level']
        if current is None:
            return 0.0
        return current - analyse(upload)['level']

    def _store(self, key, upload, gain):
        previous = self._settings.sounds.get(key)
        slug = re.sub(r'[^a-z0-9]+', '-', key.lower()).strip('-') or 'sound'
        filename = f'{slug}-{secrets.token_hex(4)}.mp3'
        self._custom_dir.mkdir(parents=True, exist_ok=True)
        convert(upload, self._custom_dir / filename, gain)
        self._cache.get(self._custom_dir / filename)
        self._settings.set_sound(key, {'file': filename})
        if previous:
            self._delete_file(previous)

    def _delete_file(self, record):
        path = self._custom_dir / record['file']
        if path.exists():
            path.unlink()

    def _report_missing_files(self):
        if self._mock_mode:
            return
        for key in {*SHIPPED_SOUNDS, *self._settings.sounds}:
            if not self.path(key).exists():
                logger.error('Sound file missing for %s: %s', key, self.path(key))


sound_library = SoundLibrary()
