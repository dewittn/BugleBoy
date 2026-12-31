from datetime import datetime

from flask import current_app

from ..services.audio import audio_player
from ..services.scheduler import bugle_scheduler


def current_status():
    now = datetime.now()
    settings = current_app.extensions['settings']
    versions = [current_app.config['BOOT_ID'], settings.version,
                current_app.extensions['schedules'].version]
    return {
        'seconds': now.hour * 3600 + now.minute * 60 + now.second,
        'last_checked': bugle_scheduler.last_checked,
        'enabled': bugle_scheduler.enabled,
        'inUse': bugle_scheduler.in_use,
        'problem': bugle_scheduler.problem,
        'playing': audio_player.now_playing(),
        'theme': settings.theme,
        'version': '.'.join(str(version) for version in versions),
    }
