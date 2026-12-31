import logging
import subprocess

from flask import Blueprint, current_app, jsonify, request

from .status import current_status

logger = logging.getLogger('bugleboy')
api_bp = Blueprint('api', __name__)

SYSTEM_COMMANDS = {
    'restart': ['sudo', '-n', '/sbin/reboot'],
    'shutdown': ['sudo', '-n', '/sbin/shutdown', '-h', 'now'],
}


@api_bp.route('/status')
def status():
    return jsonify(current_status())


@api_bp.route('/toggle', methods=['POST'])
def toggle():
    from ..services.scheduler import bugle_scheduler

    wanted = (request.get_json(silent=True) or {}).get('enabled')
    if wanted is None:
        bugle_scheduler.toggle()
    elif wanted:
        bugle_scheduler.enable()
    else:
        bugle_scheduler.disable()
    return jsonify(current_status())


@api_bp.route('/theme', methods=['PUT'])
def theme():
    body = request.get_json(silent=True)
    wanted = body.get('theme') if isinstance(body, dict) else None
    try:
        current_app.extensions['settings'].theme = wanted
    except ValueError as error:
        return jsonify({'error': str(error)}), 400
    return jsonify(current_status())


@api_bp.route('/play/<sound_name>', methods=['POST'])
def play(sound_name):
    from ..services.audio import audio_player

    try:
        audio_player.play(sound_name)
    except ValueError as error:
        return jsonify({'error': str(error)}), 400
    except Exception:
        logger.exception('Error playing sound %s', sound_name)
        return jsonify({'error': f'{sound_name} could not be played'}), 500
    return jsonify(current_status())


@api_bp.route('/stop', methods=['POST'])
def stop():
    from ..services.audio import audio_player

    audio_player.stop()
    return jsonify(current_status())


@api_bp.route('/system/<action>', methods=['POST'])
def system(action):
    if action not in SYSTEM_COMMANDS:
        return jsonify({'error': f'Unknown action: {action}'}), 404
    if current_app.config['MOCK_AUDIO']:
        return jsonify({'success': True, 'message': f'[MOCK] Would {action} system'})

    logger.info('System %s requested', action)
    result = subprocess.run(SYSTEM_COMMANDS[action], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if result.returncode != 0:
        logger.error('System %s failed: %s', action, result.stderr.decode('utf-8', 'replace').strip())
        return jsonify({'error': f'The Pi would not {action}'}), 500
    return jsonify({'success': True, 'message': f'System {action} started'})
