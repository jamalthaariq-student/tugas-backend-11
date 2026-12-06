import datetime
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from marshmallow import ValidationError
from pymongo.errors import PyMongoError
from bson import ObjectId
from bson.errors import InvalidId
from app.extensions import get_mongo, get_collection
from app.utils.response_helper import success_response, fail_response, error_response
from app.schemas.mytani_schema import MongoLogCreateSchema, MongoLogUpdateSchema
from app.routes.auth_jwt_routes import role_required

mongo_bp = Blueprint('mongo_logs', __name__, url_prefix='/api/v1/logs')
log_create_schema = MongoLogCreateSchema()
log_update_schema = MongoLogUpdateSchema()


def _logs():
    return get_collection('activity_logs')


def _parse_and_validate(schema):
    if not request.is_json:
        return None, (jsonify({"status": "fail", "message": "Header Content-Type wajib application/json"}), 400)
    raw = request.get_json(silent=True)
    if raw is None:
        return None, (jsonify({"status": "fail", "message": "Sintaksis JSON pada request body rusak atau kosong"}), 400)
    try:
        return schema.load(raw), None
    except ValidationError as err:
        return None, (jsonify({"status": "fail", "message": "Validasi data input gagal", "errors": err.messages}), 422)


@mongo_bp.route('/health', methods=['GET'])
def mongo_health():
    mongo_ext = get_mongo()
    db_name = mongo_ext.db.name if mongo_ext.db is not None else "unknown"
    if not mongo_ext.ping():
        return error_response(message=f"MongoDB ({db_name}) tidak merespons.", code=503)
    return success_response(data={"database": db_name}, message="Koneksi MongoDB aktif", code=200)


@mongo_bp.route('', methods=['GET'])
@jwt_required()
def get_all_logs():
    try:
        logs = list(_logs().find().sort("timestamp", -1).limit(20))
        for log in logs:
            log['_id'] = str(log['_id'])
        return success_response(data=logs, pagination={"total_items": len(logs), "limit": 20}, code=200)
    except PyMongoError as e:
        return error_response(message=f"Gagal mengakses MongoDB: {str(e)}", code=500)


@mongo_bp.route('/<string:log_id>', methods=['GET'])
@jwt_required()
def get_log_by_id(log_id):
    try:
        log = _logs().find_one({"_id": ObjectId(log_id)})
        if not log:
            return fail_response({"log": "Dokumen log tidak ditemukan"}, code=404)
        log['_id'] = str(log['_id'])
        return success_response(data=log, code=200)
    except InvalidId:
        return fail_response({"log_id": "Format ObjectId tidak valid (harus 24 karakter hex)"}, code=400)
    except PyMongoError as e:
        return error_response(message=f"Gagal mengakses MongoDB: {str(e)}", code=500)


@mongo_bp.route('', methods=['POST'])
@jwt_required()
@role_required('admin')
def create_log():
    validated_data, err_response = _parse_and_validate(log_create_schema)
    if err_response:
        return err_response

    log_document = {
        "user_id": validated_data["user_id"],
        "action": validated_data["action"],
        "source": "manual",
        "metadata": validated_data.get("metadata", {}),
        "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat()
    }

    try:
        result = _logs().insert_one(log_document)
        log_document['_id'] = str(result.inserted_id)
        return success_response(data=log_document, message="Log aktivitas berhasil tersimpan ke MongoDB", code=201)
    except PyMongoError as e:
        return error_response(message=f"Gagal menyimpan dokumen: {str(e)}", code=500)


@mongo_bp.route('/<string:log_id>', methods=['PUT'])
@jwt_required()
@role_required('admin')
def update_log(log_id):
    validated_data, err_response = _parse_and_validate(log_update_schema)
    if err_response:
        return err_response

    if not validated_data:
        return fail_response({"fields": "Tidak ada field valid untuk diperbarui"}, code=400)

    validated_data["updated_at"] = datetime.datetime.now(datetime.timezone.utc).isoformat()

    try:
        res = _logs().update_one({"_id": ObjectId(log_id)}, {"$set": validated_data})
        if res.matched_count == 0:
            return fail_response({"log": "Dokumen log tidak ditemukan"}, code=404)
        return success_response(message="Dokumen log berhasil diperbarui", code=200)
    except InvalidId:
        return fail_response({"log_id": "Format ObjectId tidak valid"}, code=400)
    except PyMongoError as e:
        return error_response(message=f"Gagal memperbarui dokumen: {str(e)}", code=500)


@mongo_bp.route('/<string:log_id>', methods=['DELETE'])
@jwt_required()
@role_required('admin')
def delete_log(log_id):
    try:
        res = _logs().delete_one({"_id": ObjectId(log_id)})
        if res.deleted_count == 0:
            return fail_response({"log": "Dokumen log tidak ditemukan"}, code=404)
        return success_response(message="Dokumen log berhasil dihapus", code=200)
    except InvalidId:
        return fail_response({"log_id": "Format ObjectId tidak valid"}, code=400)
    except PyMongoError as e:
        return error_response(message=f"Gagal menghapus dokumen: {str(e)}", code=500)