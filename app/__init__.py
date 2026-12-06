import os
import logging
from flask import Flask, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from app.config import Config
from app.extensions import mongo
from app.models import db
from app.models.user_model import User  # noqa: F401
from app.models.land_model import Land  # noqa: F401
from app.models.plant_model import Plant  # noqa: F401
from app.routes.user_routes import user_bp
from app.routes.land_routes import land_bp
from app.routes.plant_routes import plant_bp
from app.routes.mongo_log_routes import mongo_bp
from app.routes.validation_routes import val_bp
from app.routes.auth_jwt_routes import auth_bp
from app.utils.activity_logger import log_activity
from app.utils.error_handlers import register_error_handlers

jwt = JWTManager()


def register_jwt_callbacks(jwt_manager):
    @jwt_manager.unauthorized_loader
    def missing_token_callback(reason):
        return jsonify({
            "status": "fail",
            "code": 401,
            "message": f"Token otorisasi diperlukan: {reason}"
        }), 401

    @jwt_manager.invalid_token_loader
    def invalid_token_callback(reason):
        return jsonify({
            "status": "fail",
            "code": 401,
            "message": f"Token JWT tidak valid: {reason}"
        }), 401

    @jwt_manager.expired_token_loader
    def expired_token_callback(jwt_header, jwt_payload):
        return jsonify({
            "status": "fail",
            "code": 401,
            "message": "Token JWT telah kedaluwarsa, silakan login ulang"
        }), 401


def configure_logging():
    os.makedirs("logs", exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        handlers=[
            logging.FileHandler("logs/app_error.log", encoding="utf-8"),
            logging.StreamHandler()
        ]
    )


def create_app():
    configure_logging()
    app = Flask(__name__)
    app.config.from_object(Config)

    CORS(
        app,
        resources={r"/api/*": {"origins": ["http://127.0.0.1:5500", "http://localhost:5500", "*"]}},
        allow_headers=["Content-Type", "Authorization"],
        methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"]
    )
    # Inisialisasi Database (MySQL & MongoDB) dan JWTManager
    db.init_app(app)
    mongo.init_app(app)
    jwt.init_app(app)
    register_jwt_callbacks(jwt)

    # Registrasi seluruh Blueprint (Pertemuan 7, 9, 10, dan 11)
    # app.register_blueprint(user_bp)
    app.register_blueprint(land_bp)
    app.register_blueprint(plant_bp)
    app.register_blueprint(mongo_bp)
    app.register_blueprint(val_bp)
    app.register_blueprint(auth_bp)

    # Global Error Handlers (400, 404, 405, 500) & Activity Logger
    register_error_handlers(app)
    app.after_request(log_activity)

    with app.app_context():
        db.create_all()

    return app