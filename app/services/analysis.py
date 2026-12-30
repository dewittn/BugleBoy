import hashlib
import logging
import math
import subprocess
import threading
from array import array
from pathlib import Path

from ..storage import read_json, write_json

logger = logging.getLogger('bugleboy')

SAMPLE_RATE = 8000
FULL_SCALE = 32768
PEAK_COUNT = 96
SILENCE_DB = -90.0
CONVERT_TIMEOUT_SECONDS = 180
ACCEPTED_FORMATS = 'mp3,wav,ogg,flac,aac,aiff,mov,mp4,m4a,3gp,3g2,mj2,matroska,webm'
UNKNOWN_ANALYSIS = {'duration': None, 'peaks': [], 'level': None}


class AudioError(ValueError):
    pass


def run_ffmpeg(source, *arguments):
    command = ['ffmpeg', '-v', 'error', '-nostdin', '-y',
               '-protocol_whitelist', 'file,pipe', '-format_whitelist', ACCEPTED_FORMATS,
               '-i', str(source), *arguments]
    try:
        result = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                timeout=CONVERT_TIMEOUT_SECONDS)
    except FileNotFoundError:
        raise AudioError('ffmpeg is not installed on this machine')
    except subprocess.TimeoutExpired:
        raise AudioError('That file took too long to read')
    if result.returncode != 0:
        logger.warning('ffmpeg could not read an audio file: %s', result.stderr.decode('utf-8', 'replace').strip())
        raise AudioError('That is not an audio file BugleBoy can play')
    return result.stdout


def analyse(path):
    samples = array('h')
    pcm = run_ffmpeg(path, '-map', '0:a:0', '-ac', '1', '-ar', str(SAMPLE_RATE), '-f', 's16le', '-')
    samples.frombytes(pcm[:len(pcm) - len(pcm) % samples.itemsize])
    if not samples:
        raise AudioError('That file has no sound in it')
    size = max(1, len(samples) // PEAK_COUNT)
    peaks = [max(map(abs, samples[i:i + size]), default=0) for i in range(0, size * PEAK_COUNT, size)]
    loudest = max(peaks) or 1
    mean_square = sum(sample * sample for sample in samples) / len(samples)
    return {
        'duration': round(len(samples) / SAMPLE_RATE, 2),
        'peaks': [round(peak / loudest * 100) for peak in peaks],
        'level': round(10 * math.log10(mean_square / FULL_SCALE ** 2), 1) if mean_square else SILENCE_DB,
    }


def convert(source, destination, gain_db=0.0):
    run_ffmpeg(source, '-map', '0:a:0', '-map_metadata', '-1', '-af', f'volume={gain_db:.1f}dB,alimiter=limit=0.97',
               '-ar', '44100', '-b:a', '192k', '-f', 'mp3', str(destination))


class AnalysisCache:
    def __init__(self, path, shipped_path):
        self._path = Path(path)
        self._shipped = read_json(shipped_path, {})
        self._known = read_json(self._path, {})
        self._failed = set()
        self._lock = threading.Lock()

    def get(self, path):
        path = Path(path)
        if not path.exists():
            return UNKNOWN_ANALYSIS
        digest = hashlib.sha1(path.read_bytes()).hexdigest()
        with self._lock:
            known = self._shipped.get(digest) or self._known.get(digest)
            if known or digest in self._failed:
                return known or UNKNOWN_ANALYSIS
            return self._analyse(path, digest)

    def _analyse(self, path, digest):
        try:
            analysis = analyse(path)
        except AudioError as error:
            logger.error('Could not analyse %s: %s', path.name, error)
            self._failed.add(digest)
            return UNKNOWN_ANALYSIS
        self._known = {**self._known, digest: analysis}
        write_json(self._path, self._known)
        return analysis
