# Pertemuan 7 — REST API Katalog Produk

## Identitas Praktikan

- **Nama:** Annan Try Muhammad Cintoro
- **NIM:** 124140061
- **Kelas:** RA

Folder tugas ini berada di `annantrymuhammadcintoro_124140061_pertemuan7` di dalam repositori praktikum.

## Deskripsi Aplikasi dan Relasi Model

Aplikasi backend REST API untuk mengelola katalog kategori dan produk. API menggunakan Flask, SQLAlchemy, validasi input dan serialisasi output Marshmallow, service layer, migrasi Alembic, serta pengujian pytest.

Terdapat dua model yang berelasi:

- `Category` memiliki banyak `Product` (one-to-many).
- `Product.category_id` adalah foreign key yang menghubungkan setiap produk ke satu kategori.
- Kategori yang masih memiliki produk tidak dapat dihapus.
- Nama kategori dan SKU produk harus unik. Harga harus lebih besar dari nol dan stok tidak boleh negatif.

Struktur utama proyek:

```text
.
├── app/
│   ├── models/       # Model SQLAlchemy
│   ├── schemas/      # Validasi dan serialisasi Marshmallow
│   ├── services/     # Logika bisnis dan akses data
│   └── routes/       # Endpoint REST API
├── migrations/       # Konfigurasi dan revisi Alembic
├── tests/            # Pengujian pytest
├── .env.example      # Template konfigurasi lokal
├── development.ini   # Konfigurasi server pserve
└── setup.py          # Package dan PasteDeploy entry point
```

## Instalasi dan Konfigurasi `.env`

Gunakan Python 3.10 atau lebih baru. Jalankan perintah dari folder tugas:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[test]"
Copy-Item .env.example .env
```

Di Linux/macOS, aktifkan environment dengan `source .venv/bin/activate` dan salin konfigurasi menggunakan `cp .env.example .env`.

File `.env` lokal menggunakan SQLite secara default:

```env
DATABASE_URL=sqlite:///catalog.db
```

Aplikasi dan Alembic sama-sama membaca `DATABASE_URL` dari `.env`. File database SQLite disimpan di `instance/catalog.db`. Jangan unggah `.env` karena dapat berisi konfigurasi lokal atau rahasia. `.env.example` disediakan sebagai template aman.

Untuk menggunakan PostgreSQL, ganti URL database di `.env` dan pasang driver PostgreSQL yang sesuai, misalnya `psycopg[binary]`:

```env
DATABASE_URL=postgresql+psycopg://user:password@localhost:5432/catalog
```

## Migrasi Database dengan Alembic

Terapkan migrasi untuk membuat tabel kategori dan produk:

```powershell
alembic upgrade head
```

Perintah Alembic lain:

```powershell
alembic current
alembic downgrade -1
```

Revisi `20261205_catalog` membuat kedua tabel, foreign key, constraint unik, dan indeks yang diperlukan.

## Menjalankan Server dengan `pserve`

Jalankan server dari folder tugas setelah instalasi package dan migrasi selesai:

```powershell
pserve development.ini --reload
```

API tersedia di `http://127.0.0.1:6543`. `pserve` menjalankan Flask WSGI application melalui PasteDeploy/Waitress. Endpoint informasi API:

- `GET /api/categories` dan `GET /api/categories/{id}`
- `POST /api/categories`, `PUT /api/categories/{id}`, `DELETE /api/categories/{id}`
- `GET /api/products` dan `GET /api/products/{id}`
- `POST /api/products`, `PUT /api/products/{id}`, `DELETE /api/products/{id}`

Request `POST` dan `PUT` menggunakan `Content-Type: application/json`. Field wajib kategori: `name`. Field wajib produk: `name`, `sku`, `price`, `stock`, dan `category_id`. Respons validasi input mengembalikan status `400`, resource tidak ditemukan `404`, dan konflik integritas data `409`.

Contoh body produk:

```json
{
  "name": "Keyboard",
  "sku": "KEY-001",
  "price": 250000,
  "stock": 10,
  "category_id": 1
}
```

## Menjalankan Pengujian dengan pytest

Dari folder tugas, jalankan:

```powershell
pytest
```

Pengujian mencakup CRUD kategori dan produk, relasi kategori pada respons, validasi data, serta penanganan foreign key dan penghapusan kategori yang masih memiliki produk. Test menggunakan SQLite in-memory, sehingga tidak mengubah database aplikasi.

## Frontend React (Bonus)

Frontend React tidak dibuat pada tugas ini; aplikasi yang dikumpulkan berfokus pada backend REST API. Jika frontend ditambahkan sebagai bonus, jalankan dengan perintah sesuai package manager dan script yang didefinisikan pada `package.json` frontend tersebut.
