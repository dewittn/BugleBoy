"""Audio playback service using VLC."""

import logging
import os
from pathlib import Path

logger = logging.getLogger('bugleboy')


class AudioPlayer:
    """VLC-based audio player with mock mode support."""

    def __init__(self):
        self._mock_mode = os.environ.get('MOCK_AUDIO', 'false').lower() == 'true'
        self._instance = None
        self._player = None
        self._sounds = {}
        self._sounds_dir = None

    def init_app(self, app):
        """Initialize with Flask app context."""
        self._mock_mode = app.config.get('MOCK_AUDIO', False)
        self._sounds_dir = app.config.get('SOUNDS_DIR')

        if not self._mock_mode:
            try:
                import vlc
                self._instance = vlc.Instance()
                self._player = self._instance.media_player_new()
                logger.info('VLC audio player initialized')
            except Exception as e:
                logger.error(f'Failed to initialize VLC: {e}')
                self._mock_mode = True
                logger.info('Falling back to mock audio mode')
        else:
            logger.info('Audio player running in mock mode')

        self._discover_sounds()

    def _discover_sounds(self):
        """Discover available sound files."""
        # Default sounds mapping (matches original BugleBoy.py)
        sound_files = {
            'Reveille': 'Reveille.mp3',
            'FirstCall': 'FirstCall.mp3',
            'Assembly': 'Assembly.mp3',
            'Recall': 'Recall.mp3',
            'MessCall': 'MessCall.mp3',
            'Quarters': 'CallToQuarters.mp3',
            'Taps': 'Taps.mp3'
        }

        # Try sounds directory first, then root
        base_paths = [self._sounds_dir, Path(self._sounds_dir).parent] if self._sounds_dir else [Path('.')]

        for name, filename in sound_files.items():
            found = False
            for base_path in base_paths:
                if base_path is None:
                    continue
                full_path = Path(base_path) / filename
                if full_path.exists():
                    self._sounds[name] = str(full_path)
                    found = True
                    break
            # In mock mode, register sound even if file doesn't exist
            if not found and self._mock_mode:
                self._sounds[name] = f'[mock]/{filename}'

        logger.info(f'Discovered {len(self._sounds)} sound files')

    def get_sounds(self):
        """Get list of available sounds."""
        return list(self._sounds.keys())

    def play(self, name):
        """Play a sound by name."""
        if name not in self._sounds:
            raise ValueError(f'Unknown sound: {name}')

        sound_path = self._sounds[name]

        if self._mock_mode:
            logger.info(f'[MOCK] Playing sound: {name} ({sound_path})')
            return

        try:
            media = self._instance.media_new(sound_path)
            self._player.set_media(media)
            self._player.play()
            logger.info(f'Playing sound: {name}')
        except Exception as e:
            logger.error(f'Error playing sound {name}: {e}')
            raise


# Global instance
audio_player = AudioPlayer()
