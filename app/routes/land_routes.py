from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from marshmallow import ValidationError
from app.repositories.land_repository import LandRepository
from app.services.land_service import LandService
from app.utils.response_helper import success_response, fail_response
from app.schemas.mytani_schema import LandCreateSchema, LandUpdateSchema
from app.routes.auth_jwt_routes import role_required

land_bp = Blueprint('land_api', __name__, url_prefix='/api/v1/lands')
repo = LandRepository()
service = LandService(repo)

land_create_schema = LandCreateSchema()
land_update_schema = LandUpdateSchema()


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


@land_bp.route('', methods=['GET'])
@jwt_required()
def get_all_lands():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 3, type=int)
    search = request.args.get('search', None, type=str)
    status = request.args.get('status', None, type=str)

    lands_data, pagination = service.get_lands(page, per_page, search, status)
    return success_response(data=lands_data, pagination=pagination, code=200)


@land_bp.route('/<int:land_id>', methods=['GET'])
@jwt_required()
def get_land_by_id(land_id):
    land_data, error_msg = service.get_land_detail(land_id)
    if error_msg:
        return fail_response({"land": error_msg}, 404)
    return success_response(data=land_data, code=200)


@land_bp.route('', methods=['POST'])
@jwt_required()
@role_required('admin')
def create_land():
    validated_data, err_response = _parse_and_validate(land_create_schema)
    if err_response:
        return err_response

    result, code = service.create_land(validated_data)
    if "errors" in result:
        return fail_response(result["errors"], code)
    return success_response(data=result["data"], message=result["message"], code=code)


@land_bp.route('/<int:land_id>', methods=['PUT'])
@jwt_required()
@role_required('admin')
def update_land(land_id):
    validated_data, err_response = _parse_and_validate(land_update_schema)
    if err_response:
        return err_response

    result, code = service.update_land(land_id, validated_data)
    if "errors" in result:
        return fail_response(result["errors"], code)
    return success_response(data=result["data"], message=result["message"], code=code)


@land_bp.route('/<int:land_id>', methods=['DELETE'])
@jwt_required()
@role_required('admin')
def delete_land(land_id):
    result, code = service.delete_land(land_id)
    if "errors" in result:
        return fail_response(result["errors"], code)
    return success_response(message=result["message"], code=code)