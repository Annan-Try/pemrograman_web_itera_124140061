from library_item import LibraryItem


class Library:
    def __init__(self) -> None:
        self.__koleksi: dict[str, LibraryItem] = {}

    def tambah_item(self, item: LibraryItem) -> None:
        if item.id in self.__koleksi:
            raise ValueError(f"ID item '{item.id}' sudah terdaftar.")
        self.__koleksi[item.id] = item

    def tampilkan_katalog(self) -> list[str]:
        item_tersedia = [
            item for item in self.__koleksi.values() if not item.is_dipinjam
        ]
        if not item_tersedia:
            print("Tidak ada item yang tersedia.")
            return []

        print("\nKatalog item yang tersedia:")
        detail_items = [item.get_detail() for item in item_tersedia]
        for detail in detail_items:
            print(f"- {detail}")
        return detail_items

    def cari_berdasarkan_id(self, item_id: str) -> LibraryItem | None:
        return self.__koleksi.get(item_id)

    def cari_berdasarkan_judul(self, judul: str) -> list[LibraryItem]:
        kata_kunci = judul.casefold()
        return [
            item
            for item in self.__koleksi.values()
            if kata_kunci in item.judul.casefold()
        ]
