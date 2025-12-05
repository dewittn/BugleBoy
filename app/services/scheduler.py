"""Background scheduler for bugle calls."""

import json
import logging
from pathlib import Path
from time import strftime, localtime
from apscheduler.schedulers.background import BackgroundScheduler

logger = logging.getLogger('bugleboy')


class BugleScheduler:
    """Scheduler that checks time and plays bugle calls."""

    def __init__(self):
        self._scheduler = BackgroundScheduler()
        self._enabled = True
        self._last_checked = ''
        self._schedule = []
        self._bugle_calls = {}
        self._schedule_dir = None
        self._current_schedule_file = None
        self._audio_player = None

    def init_app(self, app):
        """Initialize with Flask app context."""
        from .audio import audio_player

        self._audio_player = audio_player
        self._audio_player.init_app(app)

        self._schedule_dir = app.config.get('SCHEDULE_DIR')
        default_schedule = app.config.get('DEFAULT_SCHEDULE', 'defualt.json')

        self.load_schedule(default_schedule)

    def load_schedule(self, filename):
        """Load schedule from JSON file."""
        schedule_path = Path(self._schedule_dir) / filename

        try:
            with open(schedule_path, 'r') as f:
                self._schedule = json.load(f)

            # Build lookup dictionary
            self._bugle_calls = {
                entry['time']: entry['file']
                for entry in self._schedule
            }

            self._current_schedule_file = filename
            logger.info(f'Loaded schedule: {filename} ({len(self._schedule)} entries)')

        except Exception as e:
            logger.error(f'Failed to load schedule {filename}: {e}')
            self._schedule = []
            self._bugle_calls = {}

    def start(self):
        """Start the scheduler."""
        if not self._scheduler.running:
            # Check every second
            self._scheduler.add_job(
                self._check_time,
                'interval',
                seconds=1,
                id='bugle_check'
            )
            self._scheduler.start()
            logger.info('Bugle scheduler started')

    def stop(self):
        """Stop the scheduler."""
        if self._scheduler.running:
            self._scheduler.shutdown()
            logger.info('Bugle scheduler stopped')

    def _check_time(self):
        """Check if a bugle should be played (runs every second)."""
        seconds = strftime('%S', localtime())

        # Only check at the start of each minute
        if seconds != '00':
            return

        if not self._enabled:
            return

        current = strftime('%I:%M %p', localtime())
        self._last_checked = current

        bugle_call = self._bugle_calls.get(current)
        if bugle_call:
            try:
                self._audio_player.play(bugle_call)
            except Exception as e:
                logger.error(f'Failed to play bugle call: {e}')

    def toggle(self):
        """Toggle enabled state."""
        self._enabled = not self._enabled
        state = 'ON' if self._enabled else 'OFF'
        logger.info(f'Bugle calls set to: {state}')

    def enable(self):
        """Enable bugle calls."""
        self._enabled = True
        logger.info('Bugle calls enabled')

    def disable(self):
        """Disable bugle calls."""
        self._enabled = False
        logger.info('Bugle calls disabled')

    @property
    def enabled(self):
        """Check if scheduler is enabled."""
        return self._enabled

    @property
    def last_checked(self):
        """Get last checked time."""
        return self._last_checked

    def get_schedule(self):
        """Get current schedule."""
        return self._schedule

    def get_sounds(self):
        """Get available sounds."""
        if self._audio_player:
            return self._audio_player.get_sounds()
        return []

    def get_schedule_files(self):
        """Get list of available schedule files."""
        if not self._schedule_dir:
            return []

        schedule_dir = Path(self._schedule_dir)
        if not schedule_dir.exists():
            return []

        return [f.name for f in schedule_dir.glob('*.json')]


# Global instance
bugle_scheduler = BugleScheduler()
