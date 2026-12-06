from sqlalchemy.exc import IntegrityError
from app.models import db
from app.models.user_model import User


class LandService:
    def __init__(self, land_repo):
        self.repo = land_repo

    def get_lands(self, page, per_page, search, status):
        paginated = self.repo.get_paginated_and_search(page, per_page, search, status)
        pagination_meta = {
            "current_page": paginated.page,
            "per_page": paginated.per_page,
            "total_pages": paginated.pages,
            "total_items": paginated.total
        }
        return [land.to_dict() for land in paginated.items], pagination_meta

    def get_land_detail(self, land_id):
        land = self.repo.get_by_id(land_id)
        if not land:
            return None, "Lahan tidak ditemukan"
        return land.to_dict(), None

    def create_land(self, data):
        data = data or {}
        errors = {}
        if not data.get('land_name'):
            errors['land_name'] = "Nama lahan wajib diisi"
        if not data.get('soil_type'):
            errors['soil_type'] = "Jenis tanah wajib dipilih"

        area_size = None
        try:
            area_size = float(data.get('area_size'))
        except (TypeError, ValueError):
            area_size = None
        if area_size is None or area_size <= 0:
            errors['area_size'] = "Luas lahan harus berupa angka lebih besar dari 0 Ha"

        user_id = None
        if not data.get('user_id'):
            errors['user_id'] = "Pemilik lahan (user_id) wajib ditentukan"
        else:
            try:
                user_id = int(data['user_id'])
            except (TypeError, ValueError):
                user_id = None
            if user_id is None:
                errors['user_id'] = "user_id harus berupa angka"
            elif not db.session.get(User, user_id):
                errors['user_id'] = "Pemilik lahan (user_id) tidak ditemukan"

        if errors:
            return {"errors": errors}, 400

        try:
            new_land = self.repo.create(
                land_name=data['land_name'],
                soil_type=data['soil_type'],
                area_size=area_size,
                location=data.get('location', 'Banyuwangi'),
                user_id=user_id,
                status=data.get('status', 'Aktif')
            )
        except IntegrityError:
            db.session.rollback()
            return {"errors": {"land": "Data lahan gagal disimpan (periksa user_id)"}}, 400

        return {"message": "Lahan baru berhasil ditambahkan", "data": new_land.to_dict()}, 201

    def update_land(self, land_id, data):
        land = self.repo.get_by_id(land_id)
        if not land:
            return {"errors": {"land": "Lahan tidak ditemukan"}}, 404

        data = data or {}
        errors = {}

        if data.get('land_name') is not None and not data.get('land_name'):
            errors['land_name'] = "Nama lahan tidak boleh kosong"

        if data.get('area_size') is not None:
            try:
                area_size = float(data['area_size'])
                if area_size <= 0:
                    errors['area_size'] = "Luas lahan harus lebih besar dari 0 Ha"
            except (TypeError, ValueError):
                errors['area_size'] = "Luas lahan harus berupa angka"

        if errors:
            return {"errors": errors}, 400

        try:
            updated_land = self.repo.update(land, data)
        except IntegrityError:
            db.session.rollback()
            return {"errors": {"land": "Data lahan gagal diperbarui"}}, 400

        return {"message": "Data lahan berhasil diperbarui", "data": updated_land.to_dict()}, 200

    def delete_land(self, land_id):
        land = self.repo.get_by_id(land_id)
        if not land:
            return {"errors": {"land": "Lahan tidak ditemukan"}}, 404

        try:
            self.repo.delete(land)
        except IntegrityError:
            db.session.rollback()
            return {"errors": {"land": "Lahan gagal dihapus karena masih terhubung dengan data lain"}}, 400

        return {"message": "Lahan berhasil dihapus"}, 200
