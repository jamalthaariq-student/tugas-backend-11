from flask import Blueprint, request, jsonify
from marshmallow import ValidationError
from app.schemas.user_schema import UserRegisterSchema

val_bp = Blueprint('validation_demo', __name__, url_prefix='/api/v1/auth-val')
register_schema = UserRegisterSchema()


@val_bp.route('/register', methods=['POST'])
def register_with_validation():
    if not request.is_json:
        return jsonify({"status": "fail", "message": "Header Content-Type wajib application/json"}), 400

    raw_payload = request.get_json(silent=True)
    if raw_payload is None:
        return jsonify({"status": "fail", "message": "Sintaksis JSON pada request body rusak atau kosong"}), 400

    try:
        validated_data = register_schema.load(raw_payload)
        safe_response_data = register_schema.dump(validated_data)
        return jsonify({
            "status": "success",
            "message": "Data registrasi valid dan siap diproses",
            "data": safe_response_data
        }), 201
    except ValidationError as err:
        return jsonify({
            "status": "fail",
            "message": "Validasi data input gagal",
            "errors": err.messages
        }), 422


@val_bp.route('/trigger-500-demo', methods=['GET'])
def trigger_server_error_demo():
    hasil = 100 / 0
    return jsonify({"hasil": hasil}), 200