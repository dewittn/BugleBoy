import logging
from flask import Flask
from .config import get_config


def create_app(config_class=None):
    """Application factory for Flask app."""
    app = Flask(__name__)

    # Load configuration
    if config_class is None:
        config_class = get_config()
    app.config.from_object(config_class)

    # Setup logging
    setup_logging(app)

    # Register blueprints
    from .routes.main import main_bp
    from .routes.api import api_bp
    app.register_blueprint(main_bp)
    app.register_blueprint(api_bp, url_prefix='/api')

    # Initialize services
    from .services.scheduler import bugle_scheduler
    bugle_scheduler.init_app(app)

    # Start scheduler if enabled
    if app.config.get('SCHEDULER_ENABLED_ON_START', True):
        bugle_scheduler.start()

    # Setup admin interface
    from .admin import setup_admin
    setup_admin(app)

    app.logger.info('BugleBoy web application initialized')

    return app


def setup_logging(app):
    """Configure logging for the application."""
    # Create logger
    logger = logging.getLogger('bugleboy')
    logger.setLevel(logging.INFO)

    # File handler
    file_handler = logging.FileHandler('bugleboy.log')
    file_handler.setLevel(logging.INFO)

    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.DEBUG if app.debug else logging.INFO)

    # Formatter
    formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)

    # Add handlers
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    # Also configure Flask's logger
    app.logger.addHandler(file_handler)
