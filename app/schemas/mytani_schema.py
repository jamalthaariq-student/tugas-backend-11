from marshmallow import Schema, fields, validate, validates, ValidationError, EXCLUDE


class LandCreateSchema(Schema):
    class Meta:
        unknown = EXCLUDE

    land_name = fields.Str(
        required=True,
        validate=validate.Length(min=3, max=100, error="Nama lahan harus 3–100 karakter."),
        error_messages={"required": "Field land_name wajib diisi."}
    )
    soil_type = fields.Str(load_default="Andosol")
    area_size = fields.Float(
        required=True,
        validate=validate.Range(min=0.01, error="Luas lahan (area_size) harus lebih dari 0 hektar."),
        error_messages={"required": "Field area_size wajib diisi.", "invalid": "area_size harus berupa angka."}
    )
    location = fields.Str(load_default="Banyuwangi")
    user_id = fields.Int(
        required=True,
        validate=validate.Range(min=1, error="user_id harus berupa bilangan bulat positif."),
        error_messages={"required": "Field user_id wajib diisi.", "invalid": "user_id harus berupa angka."}
    )
    status = fields.Str(
        load_default="Aktif",
        validate=validate.OneOf(["Aktif", "Tidak Aktif", "Bera"], error="Status lahan tidak valid.")
    )


class LandUpdateSchema(Schema):
    class Meta:
        unknown = EXCLUDE

    land_name = fields.Str(validate=validate.Length(min=3, max=100))
    soil_type = fields.Str()
    area_size = fields.Float(validate=validate.Range(min=0.01, error="Luas lahan harus lebih dari 0."))
    location = fields.Str()
    status = fields.Str(validate=validate.OneOf(["Aktif", "Tidak Aktif", "Bera"]))


class PlantCreateSchema(Schema):
    class Meta:
        unknown = EXCLUDE

    plant_name = fields.Str(
        required=True,
        validate=validate.Length(min=2, max=100, error="Nama tanaman harus 2–100 karakter."),
        error_messages={"required": "Field plant_name wajib diisi."}
    )
    plant_type = fields.Str(
        required=True,
        error_messages={"required": "Field plant_type wajib diisi."}
    )
    quantity = fields.Int(
        required=True,
        validate=validate.Range(min=1, error="Jumlah tanaman (quantity) minimal 1."),
        error_messages={"required": "Field quantity wajib diisi.", "invalid": "quantity harus berupa angka bulat."}
    )
    land_id = fields.Int(
        required=True,
        validate=validate.Range(min=1, error="land_id harus berupa angka positif."),
        error_messages={"required": "Field land_id wajib diisi.", "invalid": "land_id harus berupa angka."}
    )
    status = fields.Str(load_default="Baik")

    @validates("plant_name")
    def validate_plant_name(self, value, **kwargs):
        if value.strip().isdigit():
            raise ValidationError("Nama tanaman tidak boleh hanya berisi angka.")


class PlantAtomicSchema(Schema):
    class Meta:
        unknown = EXCLUDE

    land_name = fields.Str(required=True, validate=validate.Length(min=3, max=100))
    soil_type = fields.Str(load_default="Andosol")
    area_size = fields.Float(load_default=1.0, validate=validate.Range(min=0.01, error="area_size harus > 0."))
    location = fields.Str(load_default="Banyuwangi")
    user_id = fields.Int(required=True, validate=validate.Range(min=1))
    plant_name = fields.Str(required=True, validate=validate.Length(min=2, max=100))
    plant_type = fields.Str(load_default="Hortikultura")
    quantity = fields.Int(load_default=100, validate=validate.Range(min=1, error="quantity minimal 1."))


class PlantUpdateSchema(Schema):
    class Meta:
        unknown = EXCLUDE

    plant_name = fields.Str(validate=validate.Length(min=2, max=100))
    plant_type = fields.Str()
    quantity = fields.Int(validate=validate.Range(min=1, error="quantity minimal 1."))
    status = fields.Str()


class MongoLogCreateSchema(Schema):
    class Meta:
        unknown = EXCLUDE

    user_id = fields.Raw(required=True, error_messages={"required": "Field user_id wajib diisi."})
    action = fields.Str(
        required=True,
        validate=validate.Length(min=3, max=100, error="Action harus 3–100 karakter."),
        error_messages={"required": "Field action wajib diisi."}
    )
    metadata = fields.Dict(load_default=dict)


class MongoLogUpdateSchema(Schema):
    class Meta:
        unknown = EXCLUDE

    action = fields.Str(validate=validate.Length(min=3, max=100))
    metadata = fields.Dict()