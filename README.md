# 🌱 MyTani Backend API — Pertemuan 11 (JWT, Multi-Role RBAC, Marshmallow & MongoDB Audit Log)

RESTful API untuk sistem manajemen lahan dan komoditas pertanian **MyTani** berbasis arsitektur **Hybrid Database (MySQL 8.0 + MongoDB 8.0)** yang dilengkapi autentikasi **JSON Web Token (JWT)**, otorisasi **Multi-Role RBAC (`admin` & `user`)**, validasi skema deklaratif **Marshmallow**, penanganan kesalahan global, serta pencatatan **Audit Trail** otomatis.

---

## 🛠️ Tech Stack & Modul Utama

* **Framework Web:** Python 3.x & Flask
* **Database Relasional (Master Data):** MySQL 8.0 (`db_mytani_backend`) & Flask-SQLAlchemy ORM (`PyMySQL`)
* **Database NoSQL (Audit & Error Logs):** MongoDB 8.0 (`db_backend_mytani`) & `PyMongo`
* **Autentikasi & Otorisasi:** `Flask-JWT-Extended` (Bearer Access Token + Custom Claims) & Custom Decorator `@role_required`
* **Keamanan Kredensial & Validasi:** `Werkzeug Security` (`generate_password_hash` / `check_password_hash`) & `Marshmallow` (`unknown = EXCLUDE`, `@validates`)
* **CORS & Error Handling:** `Flask-CORS` & Global Error Handlers dalam format standar **JSend** (`success`, `fail`, `error`)

---

## 📂 Struktur Direktori Proyek

```text
tugas-pertemuan-11/
├── app/
│   ├── __init__.py              # Application Factory, Inisialisasi MySQL, MongoDB, JWT, CORS & Error Handlers
│   ├── config.py                # Konfigurasi URI MySQL (PyMySQL), MONGO_URI, & JWT_SECRET_KEY
│   ├── extensions.py            # Singleton Koneksi MongoDB (get_collection & Health Check)
│   ├── models/                  # Layer 1: ORM Entities (MySQL)
│   │   ├── __init__.py
│   │   ├── user_model.py        # Model User dengan password_hash, set_password() & check_password()
│   │   ├── land_model.py        # Model Lahan Pertanian
│   │   └── plant_model.py       # Model Komoditas Tanaman
│   ├── schemas/                 # Deklaratif Marshmallow Validation Schemas
│   │   ├── __init__.py
│   │   ├── user_schema.py       # UserRegisterSchema, UserLoginSchema, UserUpdateSchema & Custom @validates
│   │   └── mytani_schema.py     # Skema Validasi Lahan, Tanaman (Regular/Atomic), & MongoDB Logs
│   ├── repositories/            # Layer 2: Data Access Layer (SQLAlchemy Queries)
│   │   ├── user_repository.py
│   │   ├── land_repository.py
│   │   └── plant_repository.py
│   ├── services/                # Layer 3: Business Logic & ACID Atomic Transactions
│   │   ├── user_service.py
│   │   ├── land_service.py
│   │   └── plant_service.py
│   ├── routes/                  # Layer 4: Presentation Layer (REST Endpoints Terproteksi JWT & RBAC)
│   │   ├── auth_jwt_routes.py   # Register, Login JWT, Custom Decorator RBAC & Audit Log Login
│   │   ├── user_routes.py
│   │   ├── land_routes.py       # CRUD Lahan MySQL (GET: user/admin, POST/PUT/DELETE: admin)
│   │   ├── plant_routes.py      # CRUD Tanaman & Atomic MySQL (GET: user/admin, POST/PUT/DELETE: admin)
│   │   ├── mongo_log_routes.py  # CRUD MongoDB Logs (GET: user/admin, POST/PUT/DELETE: admin)
│   │   └── validation_routes.py
│   └── utils/
│       ├── response_helper.py   # Standarisasi JSON Envelope (JSend)
│       ├── activity_logger.py   # Hook after_request Audit Log Otomatis ke MongoDB
│       └── error_handlers.py    # Global Error Handler (400, 401, 403, 404, 405, 422, 500)
├── logs/
│   └── app_error.log            # Berkas penyimpanan log internal server
├── requirements.txt             # Daftar dependensi Python
└── run.py                       # Entry point server Flask (port 5000)
```

---

## ⚙️ Panduan Instalasi & Menjalankan Server

### 1. Clone Repositori & Masuk ke Direktori Proyek
```bash
git clone https://github.com/jamalthaariq-student/tugas-backend-11.git
cd tugas-backend-11
```

### 2. Buat & Aktifkan Virtual Environment
```bash
python3 -m venv venv
source venv/bin/activate        # Linux / macOS
# venv\Scripts\activate         # Windows
```

### 3. Instal Seluruh Dependensi
```bash
pip install -r requirements.txt
```

### 4. Konfigurasi Environment / Database (`app/config.py`)
Pastikan layanan **MySQL 8.0** (port `3306`, database `db_mytani_backend`) dan **MongoDB 8.0** (port `27017`, database `db_backend_mytani`) sudah berjalan, lalu sesuaikan variabel konfigurasi bila diperlukan:
* `SQLALCHEMY_DATABASE_URI`: `mysql+pymysql://root:<password>@localhost:3306/db_mytani_backend`
* `MONGO_URI`: `mongodb://localhost:27017/`
* `JWT_SECRET_KEY`: Kunci rahasia penandatanganan token JWT

### 5. Jalankan Aplikasi Backend
```bash
python run.py
```
Server akan berjalan di **`http://127.0.0.1:5000`**.

---

## 🔐 Matriks Autentikasi & Otorisasi Endpoint (RBAC)

| Modul / Sumber Data | Method & Endpoint | Proteksi Keamanan | Hak Akses Role |
| :--- | :--- | :--- | :--- |
| **Auth (MySQL)** | `POST /api/v1/auth/register` | Publik + Marshmallow Schema | Publik |
| **Auth (MySQL)** | `POST /api/v1/auth/login` | Publik + Audit Log MongoDB | Publik |
| **Auth (MySQL)** | `GET /api/v1/auth/profile` | `@jwt_required()` | `user` & `admin` |
| **Auth (MySQL)** | `GET /api/v1/auth/admin-only` | `@jwt_required()` + `@role_required('admin')` | `admin` saja |
| **Lands (MySQL)** | `GET /api/v1/lands` | `@jwt_required()` | `user` & `admin` |
| **Lands (MySQL)** | `POST / PUT / DELETE /api/v1/lands` | `@jwt_required()` + `@role_required('admin')` | `admin` saja |
| **Plants (MySQL)** | `GET /api/v1/plants` | `@jwt_required()` | `user` & `admin` |
| **Plants (MySQL)** | `POST / PUT / DELETE /api/v1/plants` | `@jwt_required()` + `@role_required('admin')` | `admin` saja |
| **Atomic (MySQL)** | `POST /api/v1/plants/atomic` | `@jwt_required()` + `@role_required('admin')` | `admin` saja |
| **Logs (MongoDB)** | `GET /api/v1/logs` | `@jwt_required()` | `user` & `admin` |
| **Logs (MongoDB)** | `POST / PUT / DELETE /api/v1/logs` | `@jwt_required()` + `@role_required('admin')` | `admin` saja |

---

## 🧪 Contoh Payload Pengujian API (Postman)

### 1. Register Akun Baru (`POST /api/v1/auth/register`)
```json
{
  "username": "jamal",
  "email": "jamal@gmail.com",
  "password": "Password123",
  "role": "user"
}
```

### 2. Login & Dapatkan JWT Token (`POST /api/v1/auth/login`)
```json
{
  "username": "jamal",
  "password": "Password123"
}
```
> **Catatan Audit Log:** Setiap upaya login (`SUCCESS` maupun `FAILED`) otomatis tercatat ke koleksi `activity_logs` pada database MongoDB `db_backend_mytani`.

### 3. Tambah Data Lahan — Khusus Admin (`POST /api/v1/lands`)
Sertakan header `Authorization: Bearer <access_token_admin>`:
```json
{
  "land_name": "Lahan Sawah Blok A",
  "soil_type": "Aluvial",
  "area_size": 2.5,
  "status": "Aktif",
  "location": "Banyuwangi",
  "user_id": 1
}
```

### 4. Ringkasan Uji Matriks Keamanan
* **`401 Unauthorized` (Tanpa Token):** Mengakses endpoint terproteksi tanpa menyertakan header `Authorization: Bearer`.
* **`401 Unauthorized` (Token Rusak / Kedaluwarsa):** Mengakses endpoint terproteksi dengan signature token JWT yang dimodifikasi atau sudah kedaluwarsa.
* **`403 Forbidden` (Role `user` pada Endpoint `admin`):** Menggunakan token sah milik akun ber-role `user` untuk melakukan mutasi (`POST`, `PUT`, `DELETE`) pada modul MySQL maupun MongoDB.
* **`200 OK` / `201 Created` (Role `admin` Sukses CRUD):** Menggunakan token akun ber-role `admin` untuk mengeksekusi operasi CRUD lintas modul.

---

## 👤 Identitas Pengembang

* **Nama:** M N Jamal Thaariq
* **NIM:** 1125102212
* **Kelas:** SP3
* **Program Studi:** Teknik Informatika — STIKOM PGRI Banyuwangi (2026)