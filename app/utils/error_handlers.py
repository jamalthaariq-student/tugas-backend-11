import datetime
import logging
import traceback
from flask import jsonify, request
from werkzeug.exceptions import HTTPException
from app.extensions import get_collection

logger = logging.getLogger("backend_error_logger")


def _log_500_to_mongo(error):
    """Simpan ringkasan error 500 ke MongoDB (non-blocking jika MongoDB mati)."""
    try:
        get_collection("error_logs").insert_one({
            "level": "ERROR",
            "status_code": 500,
            "method": request.method,
            "path": request.path,
            "error_type": type(error).__name__,
            "message": str(error),
            "traceback": traceback.format_exc()[-1500:],
            "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat()
        })
    except Exception:
        pass


def register_error_handlers(app):
    @app.errorhandler(400)
    def bad_request_handler(error):
        return jsonify({
            "status": "fail",
            "code": 400,
            "message": getattr(error, "description", "Permintaan tidak valid atau format JSON rusak")
        }), 400

    @app.errorhandler(404)
    def not_found_handler(error):
        return jsonify({
            "status": "error",
            "code": 404,
            "message": f"Endpoint URI '{request.path}' tidak ditemukan pada server"
        }), 404

    @app.errorhandler(405)
    def method_not_allowed_handler(error):
        return jsonify({
            "status": "error",
            "code": 405,
            "message": f"Metode HTTP '{request.method}' tidak diizinkan untuk endpoint '{request.path}'"
        }), 405

    @app.errorhandler(Exception)
    def unhandled_exception_handler(error):
        if isinstance(error, HTTPException):
            return jsonify({
                "status": "error",
                "code": error.code,
                "message": error.description
            }), error.code

        logger.exception(f"Unhandled Server Error pada {request.method} {request.path}: {str(error)}")
        _log_500_to_mongo(error)

        return jsonify({
            "status": "error",
            "code": 500,
            "message": "Terjadi kesalahan internal pada server. Silakan hubungi administrator."
        }), 500