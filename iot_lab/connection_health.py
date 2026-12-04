"""Local HOME worker liveness, separate from device readiness and patient data."""
import json
import math
import os
import secrets
import time
from contextlib import contextmanager
from pathlib import Path

HEALTH_PATH = Path(__file__).resolve().parent / 'data' / 'antam-worker-health.json'
HEARTBEAT_MAX_AGE = 15


@contextmanager
def single_worker(*, path=HEALTH_PATH.with_suffix('.lock')):
    """Hold an OS lock for the lifetime of the local HOME collector."""
    path = Path(path)
    if path.is_symlink():
        raise RuntimeError('unsafe_lock_path')
    path.parent.mkdir(parents=True, exist_ok=True)
    stream = path.open('a+b')
    locked = False
    try:
        stream.seek(0, 2)
        if stream.tell() == 0:
            stream.write(b'0');stream.flush()
        stream.seek(0)
        try:
            if os.name == 'nt':
                import msvcrt
                msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(stream.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            locked = True
        except OSError as exc:
            raise RuntimeError('collector_already_running') from exc
        yield
    finally:
        if locked:
            stream.seek(0)
            if os.name == 'nt':
                import msvcrt
                msvcrt.locking(stream.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                import fcntl
                fcntl.flock(stream.fileno(), fcntl.LOCK_UN)
        stream.close()


def write_heartbeat(site_id, mqtt_connected, *, path=HEALTH_PATH, now=None):
    path = Path(path)
    if path.is_symlink():
        raise ValueError('unsafe_health_path')
    path.parent.mkdir(parents=True, exist_ok=True)
    data = {'version': 1, 'site_id': site_id, 'pid': os.getpid(),
            'observed_at': time.time() if now is None else now,
            'mqtt_connected': bool(mqtt_connected)}
    temporary = path.with_name(path.name + '.' + secrets.token_hex(6) + '.tmp')
    try:
        with temporary.open('x', encoding='utf-8') as stream:
            json.dump(data, stream)
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def read_connection_health(site_id, *, path=HEALTH_PATH, now=None):
    result = {'website': 'online', 'collector': 'unknown', 'mqtt': 'unknown'}
    try:
        path = Path(path)
        if path.is_symlink() or path.stat().st_size > 2048:
            return result
        data = json.loads(path.read_text(encoding='utf-8'))
        if not isinstance(data, dict):
            return result
        stamp = data['observed_at']
        if (data.get('version') != 1 or data.get('site_id') != site_id or
                type(stamp) not in (float, int) or not math.isfinite(stamp) or
                type(data.get('mqtt_connected')) is not bool):
            return result
        age = (time.time() if now is None else now) - stamp
        if age < -5:
            return result
        result['collector'] = 'online' if age <= HEARTBEAT_MAX_AGE else 'stale'
        if result['collector'] == 'online':
            result['mqtt'] = 'online' if data['mqtt_connected'] else 'disconnected'
    except (OSError, ValueError, KeyError, TypeError):
        pass
    return result
