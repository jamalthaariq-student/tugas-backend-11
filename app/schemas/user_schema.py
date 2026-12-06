from marshmallow import Schema, fields, validate, validates, ValidationError, EXCLUDE


class UserRegisterSchema(Schema):
    class Meta:
        unknown = EXCLUDE

    username = fields.Str(
        required=True,
        validate=[
            validate.Length(min=4, max=30, error="Username harus 4 hingga 30 karakter."),
            validate.Regexp(r'^[a-zA-Z0-9_]+$', error="Username hanya boleh huruf, angka, dan underscore.")
        ],
        error_messages={"required": "Field username wajib diisi."}
    )
    email = fields.Email(
        required=True,
        error_messages={"required": "Field email wajib diisi.", "invalid": "Format email tidak valid."}
    )
    password = fields.Str(
        required=True,
        load_only=True,
        validate=validate.Length(min=8, error="Password minimal harus 8 karakter."),
        error_messages={"required": "Field password wajib diisi."}
    )
    role = fields.Str(
        load_default="user",
        validate=validate.OneOf(["user", "admin"], error="Role hanya 'user' atau 'admin'.")
    )

    @validates("username")
    def validate_reserved(self, value, **kwargs):
        if value.lower() in {"root", "superuser", "system"}:
            raise ValidationError(f"Username '{value}' tidak diperbolehkan.")


class UserLoginSchema(Schema):
    class Meta:
        unknown = EXCLUDE

    username = fields.Str(required=True, error_messages={"required": "Field username wajib diisi."})
    password = fields.Str(required=True, load_only=True, error_messages={"required": "Field password wajib diisi."})


class UserUpdateSchema(Schema):
    class Meta:
        unknown = EXCLUDE

    username = fields.Str(
        validate=[
            validate.Length(min=4, max=30, error="Username harus 4 hingga 30 karakter."),
            validate.Regexp(r'^[a-zA-Z0-9_]+$', error="Username hanya boleh huruf, angka, dan underscore.")
        ]
    )
    email = fields.Email(error_messages={"invalid": "Format email tidak valid."})
    password = fields.Str(
        load_only=True,
        validate=validate.Length(min=8, error="Password minimal harus 8 karakter.")
    )

    @validates("username")
    def validate_reserved(self, value, **kwargs):
        if value and value.lower() in {"root", "superuser", "system"}:
            raise ValidationError(f"Username '{value}' tidak diperbolehkan.")