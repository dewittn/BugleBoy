import tempfile
from contextlib import contextmanager
from pathlib import Path

from flask import Blueprint, current_app, jsonify, request, send_file

from ..models import ScheduleError
from ..services.analysis import AudioError
from ..services.sounds import SoundInUse, SoundNotFound, sound_library
from .status import current_status

sounds_bp = Blueprint('sounds', __name__)


@sounds_bp.errorhandler(AudioError)
@sounds_bp.errorhandler(ScheduleError)
def report_audio_error(error):
    codes = {SoundNotFound: 404, SoundInUse: 409}
    return jsonify({'error': str(error)}), codes.get(type(error), 400)


@contextmanager
def uploaded_file():
    upload = request.files.get('file')
    if upload is None:
        raise AudioError('Choose an audio file first')
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / 'upload'
        upload.save(str(path))
        yield path


def require_sound(key):
    if key not in sound_library.keys():
        raise SoundNotFound(f'There is no sound called {key}')


@sounds_bp.route('/sounds/<key>/audio')
def audio(key):
    require_sound(key)
    path = sound_library.path(key)
    if not path.exists():
        raise SoundNotFound(f'{key} has no audio file')
    return send_file(str(path), mimetype='audio/mpeg', conditional=True)


@sounds_bp.route('/sounds/<key>', methods=['PUT'])
def replace(key):
    require_sound(key)
    with uploaded_file() as path:
        sound_library.replace(key, path, match_volume=request.form.get('matchVolume') == 'true')
    return jsonify({'status': current_status()})


@sounds_bp.route('/sounds', methods=['POST'])
def add():
    with uploaded_file() as path:
        key = sound_library.add(request.form.get('name', ''), path)
    return jsonify({'key': key, 'status': current_status()})


@sounds_bp.route('/sounds/<key>', methods=['DELETE'])
def remove(key):
    sound_library.remove_custom(key, current_app.extensions['schedules'].names_using(key))
    return jsonify({'status': current_status()})
