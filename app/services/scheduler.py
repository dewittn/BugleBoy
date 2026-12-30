import logging
from datetime import datetime

from apscheduler.schedulers.background import BackgroundScheduler

from ..models import ScheduleError

logger = logging.getLogger('bugleboy')


def minute_of_day(moment):
    return moment.hour * 60 + moment.minute


class BugleScheduler:
    def __init__(self):
        self._scheduler = BackgroundScheduler()
        self._enabled = True
        self._last_minute = None
        self._last_checked = ''
        self._entries = []
        self._sounds_by_minute = {}
        self._problem = None
        self._schedules = None
        self._settings = None
        self._audio_player = None

    def init_app(self, app, schedules, settings, audio_player):
        self._schedules = schedules
        self._settings = settings
        self._audio_player = audio_player
        self._last_minute = minute_of_day(datetime.now())
        if settings.in_use is None:
            settings.in_use = app.config['DEFAULT_SCHEDULE']
        self.reload()

    def use(self, name):
        self._schedules.load_schedule(name)
        self._settings.in_use = name
        self.reload()

    def reload(self):
        name = self._settings.in_use
        try:
            entries = self._schedules.load_schedule(name)
        except ScheduleError as error:
            logger.error('Failed to load schedule %s: %s', name, error)
            self._entries, self._sounds_by_minute, self._problem = [], {}, str(error)
            return
        self._entries = entries
        self._sounds_by_minute = {entry.minutes: entry.file for entry in entries}
        self._problem = None
        logger.info('Loaded schedule: %s (%d entries)', name, len(entries))

    def start(self):
        if self._scheduler.running:
            return
        self._scheduler.add_job(self._check_time, 'interval', seconds=1, id='bugle_check', coalesce=True)
        self._scheduler.start()
        logger.info('Bugle scheduler started')

    def _check_time(self):
        now = datetime.now()
        minute = minute_of_day(now)
        if minute == self._last_minute:
            return
        self._last_minute = minute
        if not self._enabled:
            return
        self._last_checked = now.strftime('%I:%M %p')
        sound = self._sounds_by_minute.get(minute)
        if sound is None:
            return
        try:
            self._audio_player.play(sound)
        except Exception:
            logger.exception('Failed to play bugle call: %s', sound)

    def toggle(self):
        if self._enabled:
            self.disable()
        else:
            self.enable()

    def enable(self):
        self._enabled = True
        logger.info('Bugle calls set to: ON')

    def disable(self):
        self._enabled = False
        logger.info('Bugle calls set to: OFF')

    @property
    def enabled(self):
        return self._enabled

    @property
    def last_checked(self):
        return self._last_checked

    @property
    def in_use(self):
        return self._settings.in_use

    @property
    def problem(self):
        return self._problem

    def get_schedule(self):
        return list(self._entries)


bugle_scheduler = BugleScheduler()
