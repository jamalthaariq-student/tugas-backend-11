from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from marshmallow import ValidationError
from app.repositories.plant_repository import PlantRepository
from app.services.plant_service import PlantService
from app.utils.response_helper import success_response, fail_response
from app.schemas.mytani_schema import PlantCreateSchema, PlantAtomicSchema, PlantUpdateSchema
from app.routes.auth_jwt_routes import role_required

plant_bp = Blueprint('plant_api', __name__, url_prefix='/api/v1/plants')
repo = PlantRepository()
service = PlantService(repo)

plant_create_schema = PlantCreateSchema()
plant_atomic_schema = PlantAtomicSchema()
plant_update_schema = PlantUpdateSchema()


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


@plant_bp.route('', methods=['GET'])
@jwt_required()
def get_all_plants():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 3, type=int)
    search = request.args.get('search', None, type=str)
    status = request.args.get('status', None, type=str)

    plants_data, pagination = service.get_plants(page, per_page, search, status)
    return success_response(data=plants_data, pagination=pagination, code=200)


@plant_bp.route('/<int:plant_id>', methods=['GET'])
@jwt_required()
def get_plant_by_id(plant_id):
    plant_data, error_msg = service.get_plant_detail(plant_id)
    if error_msg:
        return fail_response({"plant": error_msg}, 404)
    return success_response(data=plant_data, code=200)


@plant_bp.route('', methods=['POST'])
@jwt_required()
@role_required('admin')
def create_plant():
    validated_data, err_response = _parse_and_validate(plant_create_schema)
    if err_response:
        return err_response

    result, code = service.create_plant(validated_data)
    if "errors" in result:
        return fail_response(result["errors"], code)
    return success_response(data=result["data"], message=result["message"], code=code)


@plant_bp.route('/atomic', methods=['POST'])
@jwt_required()
@role_required('admin')
def create_plant_and_land_atomic():
    validated_data, err_response = _parse_and_validate(plant_atomic_schema)
    if err_response:
        return err_response

    result, code = service.create_plant_and_land_atomic(validated_data)
    if "errors" in result:
        return fail_response(result["errors"], code)
    return success_response(data=result["data"], message=result["message"], code=code)


@plant_bp.route('/<int:plant_id>', methods=['PUT'])
@jwt_required()
@role_required('admin')
def update_plant(plant_id):
    validated_data, err_response = _parse_and_validate(plant_update_schema)
    if err_response:
        return err_response

    result, code = service.update_plant(plant_id, validated_data)
    if "errors" in result:
        return fail_response(result["errors"], code)
    return success_response(data=result["data"], message=result["message"], code=code)


@plant_bp.route('/<int:plant_id>', methods=['DELETE'])
@jwt_required()
@role_required('admin')
def delete_plant(plant_id):
    result, code = service.delete_plant(plant_id)
    if "errors" in result:
        return fail_response(result["errors"], code)
    return success_response(message=result["message"], code=code)