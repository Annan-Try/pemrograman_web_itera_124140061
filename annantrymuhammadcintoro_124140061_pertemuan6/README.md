# Praktikum Pertemuan 6 — RESTful API Mahasiswa dan Matakuliah

## Identitas Praktikan
- **Nama Lengkap:** Annan Try Muhammad Cintoro
- **NIM:** 124140061
- **Kelas Praktikum:** RA

## Deskripsi Aplikasi

Aplikasi RESTful API berbasis Pyramid untuk mengelola data mahasiswa dan
matakuliah. Aplikasi menggunakan SQLAlchemy ORM, PostgreSQL, URL Dispatch,
validasi data, dan migrasi Alembic. Setiap resource mendukung operasi CRUD
(create, read, update, delete) dan respons JSON.

Model Mahasiswa menyimpan `nama`, `nim`, `jurusan`, dan `angkatan`; NIM harus
unik. Model Matakuliah menyimpan `kode_mk`, `nama_mk`, `sks`, dan `semester`;
kode matakuliah harus unik serta SKS/semester wajib positif. Skrip seed
menambahkan contoh data untuk kedua model dengan aman tanpa menduplikasi data.

## Struktur Folder

```
annantrymuhammadcintoro_124140061_pertemuan6/
├── development.ini
├── production.ini
├── setup.py
├── README.md
├── .gitignore
├── screenshots/
│   ├── mahasiswa-api-tests.png
│   ├── mahasiswa-api-tests.txt
│   ├── matakuliah-api-tests.png
│   └── matakuliah-api-tests.txt
└── pyramid_mahasiswa/
    ├── __init__.py
    ├── routes.py
    ├── alembic/
    │   ├── env.py
    │   ├── script.py.mako
    │   └── versions/
    │       ├── 20261112_create_mahasiswa_table.py
    │       └── 20261112_create_matakuliah_table.py
    ├── models/
    │   ├── __init__.py
    │   ├── meta.py
    │   ├── mahasiswa.py
    │   └── matakuliah.py
    ├── scripts/
    │   ├── __init__.py
    │   ├── initialize_db.py
    │   ├── test_api.py
    │   └── capture_api_screenshots.py
    └── views/
        ├── __init__.py
        ├── default.py
        ├── mahasiswa.py
        └── matakuliah.py
```

## Instalasi Lingkungan

Jalankan perintah dari folder proyek menggunakan PowerShell. Pastikan Python
3.10+ dan PostgreSQL sudah terpasang serta service PostgreSQL sedang aktif.
Buat database bernama `pyramid_mahasiswa` (contoh menggunakan `psql`):

```powershell
createdb -U postgres pyramid_mahasiswa
```

Buat virtual environment, aktifkan, dan pasang aplikasi beserta dependensinya:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -e ".[test]"
```

Jika PowerShell menolak aktivasi virtual environment, izinkan aktivasi untuk
sesi terminal saat ini, lalu aktifkan ulang:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

Konfigurasi default pada `development.ini` menggunakan koneksi berikut:

```text
postgresql+psycopg://postgres:postgres@localhost:5432/pyramid_mahasiswa
```

Jika konfigurasi PostgreSQL kamu berbeda, atur `DATABASE_URL` sebelum
menjalankan migrasi, seed, dan server. Contoh:

```powershell
$env:DATABASE_URL = "postgresql+psycopg://postgres:password_kamu@localhost:5432/pyramid_mahasiswa"
```

## Migrasi Database dan Seed

Dari root folder proyek, jalankan migrasi untuk membuat kedua tabel:

```powershell
alembic -c development.ini upgrade head
```

Untuk melihat status migrasi atau membuat revisi selanjutnya:

```powershell
alembic -c development.ini current
alembic -c development.ini revision --autogenerate -m "deskripsi perubahan"
alembic -c development.ini upgrade head
```

Isi tiga data contoh mahasiswa dan tiga matakuliah:

```powershell
python -m pyramid_mahasiswa.scripts.initialize_db
```

## Otomatisasi Pengujian API

Dari root proyek, jalankan pengujian semua endpoint:

```powershell
python -m pyramid_mahasiswa.scripts.test_api
```

Skrip menjalankan migrasi Alembic pada SQLite sementara, membuka server WSGI
lokal, lalu mengirim request HTTP aktual lewat `curl.exe`. Pengujian mencakup
GET daftar/detail, POST, PUT, DELETE, validasi `400`, resource hilang `404`, dan
NIM/kode duplikat `409` untuk kedua resource. Untuk mengulang pengujian sekaligus
mengambil screenshot dari jendela PowerShell yang menjalankan cURL, jalankan:

```powershell
python -m pyramid_mahasiswa.scripts.capture_api_screenshots
```

Perintah kedua membuka jendela PowerShell tersendiri untuk tiap resource dan
menyimpan tangkapan layar jendela tersebut beserta log asli di `screenshots/`.

> Pengujian otomatis ini memakai SQLite sementara agar tidak mengubah database
> praktikan. Untuk verifikasi PostgreSQL, tetap jalankan migrasi dengan
> `alembic -c development.ini upgrade head`, jalankan server, lalu uji cURL
> menggunakan contoh pada bagian endpoint.

## Menjalankan Server

Server development berjalan di `http://127.0.0.1:6543`:

```powershell
pserve development.ini --reload
```

Untuk konfigurasi production:

```powershell
pserve production.ini
```

Endpoint informasi dasar tersedia di `GET /`. API JSON berada di `/api/mahasiswa`
dan `/api/matakuliah`.

## Endpoint Mahasiswa

Field wajib untuk `POST` dan `PUT`: `nama`, `nim`, `jurusan`, `angkatan`.
`angkatan` wajib integer positif dan `nim` harus unik.

| Metode | Endpoint | Fungsi |
|---|---|---|
| GET | `/api/mahasiswa` | Daftar seluruh mahasiswa |
| GET | `/api/mahasiswa/{id}` | Detail mahasiswa |
| POST | `/api/mahasiswa` | Menambahkan mahasiswa |
| PUT | `/api/mahasiswa/{id}` | Memperbarui semua field mahasiswa |
| DELETE | `/api/mahasiswa/{id}` | Menghapus mahasiswa |

Contoh body JSON:

```json
{
  "nama": "Annan Try Muhammad Cintoro",
  "nim": "124140061",
  "jurusan": "Teknik Informatika",
  "angkatan": 2024
}
```

## Endpoint Matakuliah

Field wajib untuk `POST` dan `PUT`: `kode_mk`, `nama_mk`, `sks`, `semester`.
`kode_mk` harus unik dan `sks`/`semester` wajib integer positif.

| Metode | Endpoint | Fungsi |
|---|---|---|
| GET | `/api/matakuliah` | Daftar seluruh matakuliah |
| GET | `/api/matakuliah/{id}` | Detail matakuliah |
| POST | `/api/matakuliah` | Menambahkan matakuliah |
| PUT | `/api/matakuliah/{id}` | Memperbarui semua field matakuliah |
| DELETE | `/api/matakuliah/{id}` | Menghapus matakuliah |

Contoh body JSON:

```json
{
  "kode_mk": "IF2110",
  "nama_mk": "Pemrograman Web",
  "sks": 3,
  "semester": 4
}
```

## Pengujian Endpoint dengan cURL

Jalankan perintah dari PowerShell setelah server menyala. `curl.exe` di bawah
ini adalah executable cURL bawaan Windows; sesuaikan ID dengan hasil respons
POST/GET di database kamu.

```powershell
# Mahasiswa: GET daftar dan detail
curl.exe http://127.0.0.1:6543/api/mahasiswa
curl.exe http://127.0.0.1:6543/api/mahasiswa/1

# Mahasiswa: POST, PUT, DELETE
curl.exe -X POST http://127.0.0.1:6543/api/mahasiswa `
  -H "Content-Type: application/json" `
  -d '{"nama":"Praktikan Uji API","nim":"124140099","jurusan":"Teknik Informatika","angkatan":2024}'
# Ganti ID_HASIL_POST dengan nilai id pada respons POST
curl.exe -X PUT http://127.0.0.1:6543/api/mahasiswa/ID_HASIL_POST `
  -H "Content-Type: application/json" `
  -d '{"nama":"Praktikan Uji API Diperbarui","nim":"124140099","jurusan":"Teknik Informatika","angkatan":2024}'
curl.exe -X DELETE http://127.0.0.1:6543/api/mahasiswa/ID_HASIL_POST

# Matakuliah: GET daftar dan detail
curl.exe http://127.0.0.1:6543/api/matakuliah
curl.exe http://127.0.0.1:6543/api/matakuliah/1

# Matakuliah: POST, PUT, DELETE
curl.exe -X POST http://127.0.0.1:6543/api/matakuliah `
  -H "Content-Type: application/json" `
  -d '{"kode_mk":"IF3199","nama_mk":"Matakuliah Uji API","sks":3,"semester":6}'
# Ganti ID_HASIL_POST dengan nilai id pada respons POST
curl.exe -X PUT http://127.0.0.1:6543/api/matakuliah/ID_HASIL_POST `
  -H "Content-Type: application/json" `
  -d '{"kode_mk":"IF3199","nama_mk":"Matakuliah Uji API Diperbarui","sks":3,"semester":6}'
curl.exe -X DELETE http://127.0.0.1:6543/api/matakuliah/ID_HASIL_POST
```

POST yang sukses mengembalikan `201`; field yang tidak lengkap/tidak valid
mengembalikan `400`; ID yang tidak ditemukan mengembalikan `404`; NIM/kode
unik yang sudah dipakai mengembalikan `409`.

## Screenshot Bukti Pengujian cURL

Berikut adalah tangkapan layar langsung dari jendela PowerShell saat pengujian
menjalankan request HTTP aktual dengan `curl.exe`. Tiap screenshot menampilkan
hasil semua operasi CRUD dan pemeriksaan validasi untuk resource terkait.

### Pengujian Mahasiswa
![Laporan pengujian endpoint Mahasiswa](screenshots/mahasiswa-api-tests.png)

Log teks: [`mahasiswa-api-tests.txt`](screenshots/mahasiswa-api-tests.txt)

### Pengujian Matakuliah
![Laporan pengujian endpoint Matakuliah](screenshots/matakuliah-api-tests.png)

Log teks: [`matakuliah-api-tests.txt`](screenshots/matakuliah-api-tests.txt)
