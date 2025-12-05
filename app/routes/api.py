"""API endpoints for BugleBoy."""

from flask import Blueprint, jsonify, request, current_app
from time import strftime, localtime
import os

api_bp = Blueprint('api', __name__)


def current_time(fmt='normal'):
    """Get current time in specified format."""
    formats = {
        'normal': '%I:%M %p',
        'full': '%I:%M:%S %p',
        'seconds': '%S'
    }
    return strftime(formats.get(fmt, formats['normal']), localtime())


@api_bp.route('/status')
def status():
    """Get current status including time, schedule, and enabled state."""
    from ..services.scheduler import bugle_scheduler

    return jsonify({
        'time': current_time('full'),
        'last_checked': bugle_scheduler.last_checked,
        'enabled': bugle_scheduler.enabled,
        'schedule': bugle_scheduler.get_schedule(),
        'sounds': bugle_scheduler.get_sounds()
    })


@api_bp.route('/toggle', methods=['POST'])
def toggle():
    """Toggle scheduler on/off."""
    from ..services.scheduler import bugle_scheduler

    bugle_scheduler.toggle()
    return jsonify({
        'enabled': bugle_scheduler.enabled,
        'message': 'Bugles ' + ('enabled' if bugle_scheduler.enabled else 'disabled')
    })


@api_bp.route('/play/<sound_name>', methods=['POST'])
def play(sound_name):
    """Play a specific sound."""
    from ..services.audio import audio_player

    try:
        audio_player.play(sound_name)
        return jsonify({'success': True, 'message': f'Playing {sound_name}'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400


@api_bp.route('/system/restart', methods=['POST'])
def restart():
    """Restart the Raspberry Pi."""
    if current_app.config.get('MOCK_AUDIO'):
        return jsonify({'success': True, 'message': '[MOCK] Would restart system'})

    os.system('/sbin/reboot')
    return jsonify({'success': True, 'message': 'Restarting...'})


@api_bp.route('/system/shutdown', methods=['POST'])
def shutdown():
    """Shutdown the Raspberry Pi."""
    if current_app.config.get('MOCK_AUDIO'):
        return jsonify({'success': True, 'message': '[MOCK] Would shutdown system'})

    os.system('/sbin/shutdown -h now')
    return jsonify({'success': True, 'message': 'Shutting down...'})
