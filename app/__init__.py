import logging
import secrets

from flask import Flask

from .access import check_access
from .config import get_config
from .models import ScheduleManager
from .settings import SettingsStore


def create_app(config_class=None):
    app = Flask(__name__)
    app.config.from_object(config_class or get_config())
    app.config['BOOT_ID'] = secrets.token_hex(4)
    app.before_request(check_access)

    setup_logging(app)
    register_routes(app)
    start_services(app)

    app.logger.info('BugleBoy web application initialized')
    return app


def register_routes(app):
    from .routes.api import api_bp
    from .routes.main import main_bp
    from .routes.schedules import schedules_bp
    from .routes.sounds import sounds_bp

    app.register_blueprint(main_bp)
    for blueprint in (api_bp, schedules_bp, sounds_bp):
        app.register_blueprint(blueprint, url_prefix='/api')


def start_services(app):
    from .services.audio import audio_player
    from .services.scheduler import bugle_scheduler
    from .services.sounds import sound_library

    settings = SettingsStore(app.config['DATA_DIR'] / 'settings.json')
    schedules = ScheduleManager(app.config['DATA_DIR'] / 'schedules')
    schedules.seed_from(app.config['SEED_SCHEDULE_DIR'])
    app.extensions['settings'] = settings
    app.extensions['schedules'] = schedules

    sound_library.init_app(app, settings)
    audio_player.init_app(app, sound_library)
    bugle_scheduler.init_app(app, schedules, settings, audio_player)
    if app.config['SCHEDULER_ENABLED_ON_START']:
        bugle_scheduler.start()


def setup_logging(app):
    logger = logging.getLogger('bugleboy')
    if logger.handlers:
        return
    logger.setLevel(logging.INFO)

    formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
    file_handler = logging.FileHandler('bugleboy.log')
    file_handler.setLevel(logging.INFO)
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.DEBUG if app.debug else logging.INFO)

    for handler in (file_handler, console_handler):
        handler.setFormatter(formatter)
        logger.addHandler(handler)
    app.logger.addHandler(file_handler)
    if not app.debug:
        logging.getLogger('werkzeug').setLevel(logging.WARNING)
