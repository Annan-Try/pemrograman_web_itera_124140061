"""Model ORM untuk data mahasiswa."""

from sqlalchemy import CheckConstraint, Integer, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from pyramid_mahasiswa.models.meta import Base


class Mahasiswa(Base):
    """Mewakili data seorang mahasiswa pada tabel mahasiswa."""

    __tablename__ = "mahasiswa"
    __table_args__ = (
        UniqueConstraint("nim", name="uq_mahasiswa_nim"),
        CheckConstraint("angkatan > 0", name="ck_mahasiswa_angkatan_positive"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    nama: Mapped[str] = mapped_column(Text, nullable=False)
    nim: Mapped[str] = mapped_column(Text, nullable=False)
    jurusan: Mapped[str] = mapped_column(Text, nullable=False)
    angkatan: Mapped[int] = mapped_column(Integer, nullable=False)

    def to_dict(self) -> dict:
        """Serialisasi data mahasiswa menjadi dictionary JSON."""
        return {
            "id": self.id,
            "nama": self.nama,
            "nim": self.nim,
            "jurusan": self.jurusan,
            "angkatan": self.angkatan,
        }
