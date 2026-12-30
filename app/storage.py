import json
import os
import tempfile
from pathlib import Path


def read_json(path, default):
    path = Path(path)
    if not path.exists():
        return default
    with open(path, 'r') as f:
        return json.load(f)


def write_json(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    handle, temporary = tempfile.mkstemp(dir=str(path.parent), prefix='.', suffix='.tmp')
    try:
        with os.fdopen(handle, 'w') as f:
            json.dump(data, f, indent=2)
            f.flush()
            os.fsync(f.fileno())
        os.chmod(temporary, 0o644)
        os.replace(temporary, str(path))
    except BaseException:
        os.unlink(temporary)
        raise
