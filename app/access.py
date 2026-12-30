import hmac
from urllib.parse import urlsplit

from flask import Response, current_app, jsonify, request

LOCAL_ADDRESSES = {'127.0.0.1', '::1'}
LOCAL_HOSTS = {'localhost', '127.0.0.1', '::1'}
FORWARDING_HEADERS = ('X-Forwarded-For', 'X-Real-IP', 'Forwarded')
READ_METHODS = {'GET', 'HEAD', 'OPTIONS'}


def is_touchscreen():
    was_forwarded = any(header in request.headers for header in FORWARDING_HEADERS)
    host = urlsplit(f'//{request.host}').hostname
    return request.remote_addr in LOCAL_ADDRESSES and host in LOCAL_HOSTS and not was_forwarded


def has_password():
    password = current_app.config['ADMIN_PASSWORD']
    given = request.authorization
    if not password or given is None:
        return False
    username_matches = _matches(given.username, current_app.config['ADMIN_USERNAME'])
    return _matches(given.password, password) and username_matches


def is_cross_site():
    origin = request.headers.get('Origin')
    if request.method in READ_METHODS or origin is None:
        return False
    return urlsplit(origin).netloc != request.host


def check_access():
    if is_cross_site():
        return jsonify({'error': 'This request came from another site'}), 403
    if is_touchscreen() or has_password():
        return None
    if not current_app.config['ADMIN_PASSWORD']:
        return Response('Remote access is off until ADMIN_PASSWORD is set.', 403)
    return Response('BugleBoy needs a password.', 401,
                    {'WWW-Authenticate': 'Basic realm="BugleBoy", charset="UTF-8"'})


def _matches(given, expected):
    return hmac.compare_digest((given or '').encode('utf-8'), expected.encode('utf-8'))
