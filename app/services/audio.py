import logging
import threading
import time

logger = logging.getLogger('bugleboy')


def output_options(device):
    if not device:
        return []
    return ['--aout=alsa', f'--alsa-audio-device={device}']


class AudioPlayer:
    def __init__(self):
        self._mock_mode = True
        self._vlc = None
        self._instance = None
        self._player = None
        self._library = None
        self._current = None
        self._lock = threading.RLock()

    def init_app(self, app, library):
        self._library = library
        self._current = None
        self._mock_mode = app.config['MOCK_AUDIO']
        if self._mock_mode:
            logger.info('Audio player running in mock mode')
            return
        import vlc
        self._vlc = vlc
        device = app.config['AUDIO_DEVICE']
        self._instance = vlc.Instance(*output_options(device))
        self._player = self._instance.media_player_new()
        logger.info('VLC audio player initialized, playing through %s', device or 'the default output')

    def play(self, name):
        if name not in self._library.keys():
            raise ValueError(f'Unknown sound: {name}')
        path = self._library.path(name)
        duration = self._library.analysis(name)['duration']
        with self._lock:
            if not self._mock_mode:
                self._player.set_media(self._instance.media_new(str(path)))
                if self._player.play() == -1:
                    raise RuntimeError(f'VLC could not play {name}')
            self._current = {'sound': name, 'started': time.monotonic(), 'duration': duration}
        logger.info('Playing sound: %s', name)

    def stop(self):
        with self._lock:
            if not self._mock_mode:
                self._player.stop()
            self._current = None

    def now_playing(self):
        with self._lock:
            if self._current is None:
                return None
            elapsed = time.monotonic() - self._current['started']
            if self._has_finished(elapsed):
                self._current = None
                return None
            return {'sound': self._current['sound'], 'elapsed': round(elapsed, 2),
                    'duration': self._current['duration']}

    def _has_finished(self, elapsed):
        if self._mock_mode:
            return elapsed >= (self._current['duration'] or 0)
        state = self._player.get_state()
        if state == self._vlc.State.Error:
            logger.error('VLC failed while playing %s', self._current['sound'])
        return state in (self._vlc.State.Ended, self._vlc.State.Stopped, self._vlc.State.Error)


audio_player = AudioPlayer()
