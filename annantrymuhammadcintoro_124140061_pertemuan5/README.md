# Tugas Pertemuan 5 — Sistem Manajemen Perpustakaan

## Identitas Mahasiswa
- **Nama Lengkap:** Annan Try Muhammad Cintoro
- **NIM:** 124140061
- **Kelas Praktikum:** RA

## Deskripsi Program

Program ini mengelola buku dan majalah dalam katalog perpustakaan. Program
menambahkan beberapa item, menampilkan item yang tersedia, mencari item melalui
ID atau judul, dan menunjukkan perubahan status saat buku dipinjam.

Empat pilar OOP diterapkan sebagai berikut:

- **Class:** `LibraryItem`, `Book`, `Magazine`, dan `Library` memodelkan item
  serta pengelolaan perpustakaan.
- **Inheritance:** `Book` dan `Magazine` mewarisi `LibraryItem`.
- **Encapsulation:** atribut status dan data dasar item menggunakan protected
  (`_dipinjam`, `_id`, `_judul`), sedangkan koleksi dikelola sebagai atribut
  private `Library.__koleksi`.
- **Polymorphism:** setiap subclass mengimplementasikan `get_detail()` dan
  `hitung_denda()` dengan detail serta tarif denda masing-masing. Katalog
  memanggil `get_detail()` tanpa perlu membedakan jenis item.

`LibraryItem` adalah abstract class. Property `is_dipinjam` menyediakan akses
terkontrol untuk membaca status peminjaman.

## Struktur Berkas

- `library_item.py`: abstract class dan subclass `Book` serta `Magazine`.
- `library.py`: koleksi, katalog item tersedia, dan pencarian item.
- `main.py`: contoh eksekusi penambahan, pencarian, dan peminjaman.

## Panduan Menjalankan Program

Pastikan Python 3.10 atau lebih baru tersedia. Buka terminal di folder ini,
lalu jalankan:

```bash
python main.py
```

## Screenshot Output

![Hasil program](<Hasil program.png>)
