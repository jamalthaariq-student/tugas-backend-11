from flask import current_app
from pymongo import MongoClient
from pymongo.errors import PyMongoError


class Mongo:
    """Koneksi MongoDB terpusat yang dipakai bersama seluruh aplikasi.

    Client dibuat sekali saat create_app() dan dipakai ulang oleh semua route,
    sehingga layer MySQL (models/repositories/services) tidak perlu diubah.
    """

    def __init__(self):
        self._client = None
        self._db = None

    def init_app(self, app):
        uri = app.config.get('MONGO_URI')
        db_name = app.config.get('MONGO_DB_NAME')
        timeout_ms = int(app.config.get('MONGO_TIMEOUT_MS', 5000))

        if not uri or not db_name:
            raise ValueError("MONGO_URI dan MONGO_DB_NAME wajib diisi pada Config")

        # MongoClient bersifat lazy: tidak error walau server sedang mati.
        self._client = MongoClient(
            uri,
            serverSelectionTimeoutMS=timeout_ms,
            uuidRepresentation='standard'
        )
        self._db = self._client[db_name]
        app.extensions['mongo'] = self

        # Cek koneksi saat startup, tapi jangan gagalkan aplikasi MySQL
        # bila MongoDB sedang belum menyala.
        try:
            self._client.admin.command('ping')
            app.logger.info("MongoDB terhubung ke database '%s'", db_name)
        except PyMongoError as e:
            app.logger.warning(
                "MongoDB belum bisa dihubungi (%s). Endpoint /api/v1/logs "
                "akan mengembalikan error sampai MongoDB aktif.", e
            )

    @property
    def client(self):
        return self._client

    @property
    def db(self):
        return self._db

    def get_collection(self, name):
        return self._db[name]

    def ping(self):
        """Kembalikan True jika server MongoDB merespons perintah ping."""
        try:
            self._client.admin.command('ping')
            return True
        except PyMongoError:
            return False

    def close(self):
        if self._client is not None:
            self._client.close()


# Instance tunggal (pola sama seperti objek `db` SQLAlchemy)
mongo = Mongo()


def get_mongo():
    """Ambil objek Mongo dari aplikasi Flask yang sedang aktif."""
    return current_app.extensions['mongo']


def get_collection(name):
    """Helper singkat: get_collection('activity_logs')."""
    return get_mongo().get_collection(name)
