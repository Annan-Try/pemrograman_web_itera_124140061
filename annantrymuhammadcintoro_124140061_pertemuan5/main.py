from library import Library
from library_item import Book, Magazine


def main() -> None:
    perpustakaan = Library()

    perpustakaan.tambah_item(
        Book("B001", "Laskar Pelangi", "Andrea Hirata", 529)
    )
    perpustakaan.tambah_item(
        Book("B002", "Bumi", "Tere Liye", 440)
    )
    perpustakaan.tambah_item(
        Magazine("M001", "National Geographic", "Edisi 12", "Desember")
    )

    print("=== SISTEM MANAJEMEN PERPUSTAKAAN ===")
    print("\nItem berhasil ditambahkan.")
    perpustakaan.tampilkan_katalog()

    print("\nPencarian berdasarkan ID 'B002':")
    item = perpustakaan.cari_berdasarkan_id("B002")
    print(item.get_detail() if item else "Item tidak ditemukan.")

    print("\nPencarian judul yang mengandung 'national':")
    hasil = perpustakaan.cari_berdasarkan_judul("national")
    if hasil:
        for hasil_item in hasil:
            print(f"- {hasil_item.get_detail()}")
    else:
        print("Item tidak ditemukan.")

    print("\nDemonstrasi status peminjaman:")
    buku = perpustakaan.cari_berdasarkan_id("B001")
    if buku:
        print(f"Status sebelum dipinjam: {buku.is_dipinjam}")
        buku.pinjam()
        print(f"Status setelah dipinjam: {buku.is_dipinjam}")
        print(f"Denda keterlambatan 3 hari: Rp{buku.hitung_denda(3):,}")

    print("\nKatalog setelah buku dipinjam:")
    perpustakaan.tampilkan_katalog()


if __name__ == "__main__":
    main()
