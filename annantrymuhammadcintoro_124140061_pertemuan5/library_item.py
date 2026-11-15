from abc import ABC, abstractmethod


class LibraryItem(ABC):
    def __init__(self, item_id: str, judul: str) -> None:
        self._id = item_id
        self._judul = judul
        self._dipinjam = False

    @property
    def id(self) -> str:
        return self._id

    @property
    def judul(self) -> str:
        return self._judul

    @property
    def is_dipinjam(self) -> bool:
        return self._dipinjam

    def pinjam(self) -> bool:
        if self._dipinjam:
            return False
        self._dipinjam = True
        return True

    def kembalikan(self) -> None:
        self._dipinjam = False

    @abstractmethod
    def hitung_denda(self, hari_terlambat: int) -> int:
        raise NotImplementedError

    @abstractmethod
    def get_detail(self) -> str:
        raise NotImplementedError


class Book(LibraryItem):
    DENDA_PER_HARI = 1000

    def __init__(
        self, item_id: str, judul: str, penulis: str, jumlah_halaman: int
    ) -> None:
        super().__init__(item_id, judul)
        self.penulis = penulis
        self.jumlah_halaman = jumlah_halaman

    def hitung_denda(self, hari_terlambat: int) -> int:
        return max(0, hari_terlambat) * self.DENDA_PER_HARI

    def get_detail(self) -> str:
        return (
            f"[Buku] ID: {self.id} | Judul: {self.judul} | "
            f"Penulis: {self.penulis} | Halaman: {self.jumlah_halaman}"
        )


class Magazine(LibraryItem):
    DENDA_PER_HARI = 500

    def __init__(
        self, item_id: str, judul: str, edisi: str, bulan: str
    ) -> None:
        super().__init__(item_id, judul)
        self.edisi = edisi
        self.bulan = bulan

    def hitung_denda(self, hari_terlambat: int) -> int:
        return max(0, hari_terlambat) * self.DENDA_PER_HARI

    def get_detail(self) -> str:
        return (
            f"[Majalah] ID: {self.id} | Judul: {self.judul} | "
            f"Edisi: {self.edisi} | Bulan: {self.bulan}"
        )
