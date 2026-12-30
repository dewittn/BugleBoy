from flask import Blueprint, current_app, jsonify, request

from ..models import ScheduleConflict, ScheduleEntry, ScheduleError, ScheduleNotFound
from ..services.scheduler import bugle_scheduler
from ..services.sounds import sound_library
from .status import current_status

schedules_bp = Blueprint('schedules', __name__)


@schedules_bp.errorhandler(ScheduleError)
def report_schedule_error(error):
    codes = {ScheduleNotFound: 404, ScheduleConflict: 409}
    return jsonify({'error': str(error)}), codes.get(type(error), 400)


def describe_schedule(schedules, name):
    try:
        return {'calls': [entry.to_call() for entry in schedules.load_schedule(name)],
                'revision': schedules.revision(name), 'problem': None}
    except ScheduleError as error:
        return {'calls': [], 'revision': None, 'problem': str(error)}


@schedules_bp.route('/library')
def library():
    schedules = current_app.extensions['schedules']
    used_sounds = {entry.file for entry in bugle_scheduler.get_schedule()}
    return jsonify({
        'status': current_status(),
        'schedules': {name: describe_schedule(schedules, name) for name in schedules.names()},
        'sounds': sound_library.describe(used_sounds),
    })


@schedules_bp.route('/schedules/<name>', methods=['PUT'])
def save(name):
    body = request.get_json(silent=True)
    if not isinstance(body, dict) or not isinstance(body.get('calls'), list):
        raise ScheduleError('A schedule needs a list of calls')
    entries = [ScheduleEntry.from_call(call) for call in body['calls']]
    known = set(sound_library.keys())
    unknown = next((entry for entry in entries if entry.file not in known), None)
    if unknown:
        raise ScheduleError(f'{unknown.name} uses {unknown.file}, which is not a sound BugleBoy has')

    revision = current_app.extensions['schedules'].save_schedule(name, entries, body.get('revision'))
    if name == bugle_scheduler.in_use:
        bugle_scheduler.reload()
    return jsonify({'revision': revision, 'status': current_status()})


@schedules_bp.route('/schedules/<name>', methods=['DELETE'])
def delete(name):
    if name == bugle_scheduler.in_use:
        raise ScheduleConflict(f'{name} is in use at camp')
    current_app.extensions['schedules'].delete_schedule(name)
    return jsonify({'status': current_status()})


@schedules_bp.route('/schedules/<name>/use', methods=['POST'])
def use(name):
    bugle_scheduler.use(name)
    return jsonify({'status': current_status()})
