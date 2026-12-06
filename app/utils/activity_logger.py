import datetime
import threading
import time

from flask import current_app, request

from app.extensions import get_collection

# Field yang isinya tidak boleh disimpan ke MongoDB
SENSITIVE_KEYS = {
    'password', 'password_confirmation', 'token', 'access_token',
    'refresh_token', 'secret', 'authorization', 'api_key'
}

# Jika MongoDB mati, jangan menunggu timeout di setiap request.
# Setelah satu kegagalan, pencatatan log dilewati selama N detik.
FAILURE_COOLDOWN_SECONDS = 30

_state = {'skip_until': 0.0}
_lock = threading.Lock()


def _sanitize(value, depth=0):
    """Sensor field sensitif dan batasi kedalaman data sebelum disimpan."""
    if depth > 5:
        return "..."
    if isinstance(value, dict):
        return {
            key: ("***" if str(key).lower() in SENSITIVE_KEYS else _sanitize(val, depth + 1))
            for key, val in value.items()
        }
    if isinstance(value, (list, tuple)):
        return [_sanitize(item, depth + 1) for item in value[:50]]
    if isinstance(value, str) and len(value) > 500:
        return value[:500] + "...(dipotong)"
    return value


def _build_entry(response):
    payload = None
    if request.is_json:
        payload = request.get_json(silent=True)
    elif request.form:
        payload = request.form.to_dict()

    body_user_id = payload.get('user_id') if isinstance(payload, dict) else None
    path_user_id = (request.view_args or {}).get('user_id')

    return {
        "user_id": body_user_id or path_user_id or "anonymous",
        "action": f"{request.method} {request.path}",
        "source": "auto",
        "metadata": {
            "method": request.method,
            "path": request.path,
            "endpoint": request.endpoint,
            "status_code": response.status_code,
            "remote_addr": request.remote_addr,
            "payload": _sanitize(payload),
        },
        "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    }


def log_activity(response):
    """after_request hook: simpan log aktivitas tulis ke MongoDB.

    Hanya method yang mengubah data (POST/PUT/PATCH/DELETE) yang dicatat,
    dan kegagalan MongoDB tidak pernah menggagalkan response API MySQL.
    """
    if request.method in ('GET', 'HEAD', 'OPTIONS'):
        return response
    if request.blueprint == 'mongo_logs':
        return response
    if response.status_code >= 400:
        return response

    now = time.monotonic()
    with _lock:
        if now < _state['skip_until']:
            return response

    try:
        get_collection('activity_logs').insert_one(_build_entry(response))
    except Exception as e:  # PyMongoError dan error serialisasi BSON
        with _lock:
            _state['skip_until'] = time.monotonic() + FAILURE_COOLDOWN_SECONDS
        current_app.logger.warning(
            "Gagal mencatat log aktivitas ke MongoDB: %s", e
        )
    return response
