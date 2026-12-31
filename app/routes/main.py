import socket

from flask import Blueprint, current_app, render_template, request

from ..access import is_touchscreen

HTTP_PORT = '80'

main_bp = Blueprint('main', __name__)


@main_bp.context_processor
def page_theme():
    return {'theme': current_app.extensions['settings'].theme}


def remote_address():
    port = request.environ.get('SERVER_PORT', HTTP_PORT)
    return socket.gethostname() + ('' if port == HTTP_PORT else f':{port}')


@main_bp.route('/')
def index():
    return render_template('index.html', is_touchscreen=is_touchscreen(), remote_address=remote_address())


@main_bp.route('/advanced')
def advanced():
    return render_template('advanced.html')
