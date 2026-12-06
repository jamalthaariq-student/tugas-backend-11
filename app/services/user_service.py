from sqlalchemy.exc import IntegrityError
from app.models import db


class UserService:
    def __init__(self, user_repo):
        self.repo = user_repo

    def get_users(self):
        users = self.repo.get_all()
        return [user.to_dict() for user in users], 200

    def get_user_by_id(self, user_id):
        user = self.repo.get_by_id(user_id)
        if not user:
            return None, "Pengguna tidak ditemukan"
        return user.to_dict(), None

    def register_user(self, data):
        data = data or {}
        if self.repo.get_by_email(data['email']):
            return {"errors": {"email": "Email sudah terdaftar!"}}, 409
        if self.repo.get_by_username(data['username']):
            return {"errors": {"username": "Username sudah terdaftar!"}}, 409

        try:
            created = self.repo.create(
                username=data['username'],
                email=data['email'],
                password=data['password'],
                role=data.get('role', 'user')
            )
        except IntegrityError:
            db.session.rollback()
            return {"errors": {"user": "Username atau email sudah terdaftar!"}}, 409

        return {"message": "Registrasi pengguna berhasil", "data": created.to_dict()}, 201

    def login_user(self, data):
        data = data or {}
        user = self.repo.get_by_username(data['username'])
        if not user or not user.check_password(data['password']):
            return {"errors": {"auth": "Kredensial username atau password salah"}}, 401

        return {"message": "Login berhasil", "data": user}, 200

    def update_user(self, user_id, data):
        user = self.repo.get_by_id(user_id)
        if not user:
            return {"errors": {"user": "Pengguna tidak ditemukan"}}, 404

        data = data or {}
        errors = {}

        if data.get('username') and data['username'] != user.username:
            if self.repo.get_by_username(data['username']):
                errors['username'] = "Username sudah digunakan oleh pengguna lain!"

        if data.get('email') and data['email'] != user.email:
            if self.repo.get_by_email(data['email']):
                errors['email'] = "Email sudah digunakan oleh pengguna lain!"

        if errors:
            return {"errors": errors}, 422

        try:
            updated_user = self.repo.update(user, data)
        except IntegrityError:
            db.session.rollback()
            return {"errors": {"user": "Username atau email sudah digunakan!"}}, 409

        return {"message": "Profil pengguna berhasil diperbarui", "data": updated_user.to_dict()}, 200