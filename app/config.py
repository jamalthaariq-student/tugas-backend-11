import os
from datetime import timedelta


class Config:
    # Konfigurasi MySQL (Pertemuan 7)
    SQLALCHEMY_DATABASE_URI = os.getenv(
        'DATABASE_URL',
        'mysql+pymysql://root:admin@localhost:3306/db_mytani_backend'
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Konfigurasi MongoDB (Pertemuan 9)
    MONGO_URI = os.getenv('MONGO_URI', 'mongodb://admin:secret@localhost:27017/')
    MONGO_DB_NAME = os.getenv('MONGO_DB_NAME', 'db_backend_mytani')

    # Konfigurasi Keamanan JWT (Pertemuan 11 - Wajib minimal 32 karakter)
    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'mytani-stikom-bwi-super-secret-jwt-key-2026')
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=2)