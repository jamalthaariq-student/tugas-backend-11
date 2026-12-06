from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required
from marshmallow import ValidationError
from app.repositories.user_repository import UserRepository
from app.services.user_service import UserService
from app.utils.response_helper import success_response, fail_response
from app.schemas.user_schema import UserRegisterSchema, UserLoginSchema, UserUpdateSchema
from app.routes.auth_jwt_routes import role_required

user_bp = Blueprint('user_api', __name__, url_prefix='/api/v1/users')
repo = UserRepository()
service = UserService(repo)

register_schema = UserRegisterSchema()
login_schema = UserLoginSchema()
update_schema = UserUpdateSchema()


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


@user_bp.route('', methods=['GET'])
@jwt_required()
@role_required('admin')
def get_all_users():
    users_data, code = service.get_users()
    return success_response(data=users_data, code=code)


@user_bp.route('/<int:user_id>', methods=['GET'])
@jwt_required()
def get_user_by_id(user_id):
    user_data, error_msg = service.get_user_by_id(user_id)
    if error_msg:
        return fail_response({"user": error_msg}, 404)
    return success_response(data=user_data, code=200)


@user_bp.route('/register', methods=['POST'])
def register():
    valid_data, err_response = _parse_and_validate(register_schema)
    if err_response:
        return err_response

    result, code = service.register_user(valid_data)
    if "errors" in result:
        return fail_response(result["errors"], code)
    return success_response(data=result["data"], message=result["message"], code=code)


@user_bp.route('/login', methods=['POST'])
def login():
    valid_data, err_response = _parse_and_validate(login_schema)
    if err_response:
        return err_response

    result, code = service.login_user(valid_data)
    if "errors" in result:
        return fail_response(result["errors"], code)

    user = result["data"]
    access_token = create_access_token(
        identity=str(user.id),
        additional_claims={"username": user.username, "role": user.role}
    )
    return success_response(
        data={"access_token": access_token, "token_type": "Bearer", "user": user.to_dict()},
        message=result["message"],
        code=code
    )


@user_bp.route('/<int:user_id>', methods=['PUT'])
@jwt_required()
@role_required('admin')
def update_user(user_id):
    valid_data, err_response = _parse_and_validate(update_schema)
    if err_response:
        return err_response

    result, code = service.update_user(user_id, valid_data)
    if "errors" in result:
        return fail_response(result["errors"], code)
    return success_response(data=result["data"], message=result["message"], code=code)

