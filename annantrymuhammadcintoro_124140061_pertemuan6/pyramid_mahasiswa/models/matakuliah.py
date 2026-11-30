"""Model ORM untuk entitas matakuliah."""

from sqlalchemy import CheckConstraint, Integer, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from pyramid_mahasiswa.models.meta import Base


class Matakuliah(Base):
    """Mewakili satu matakuliah yang tersimpan pada tabel matakuliah."""

    __tablename__ = "matakuliah"
    __table_args__ = (
        UniqueConstraint("kode_mk", name="uq_matakuliah_kode_mk"),
        CheckConstraint("sks > 0", name="ck_matakuliah_sks_positive"),
        CheckConstraint("semester > 0", name="ck_matakuliah_semester_positive"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    kode_mk: Mapped[str] = mapped_column(Text, nullable=False)
    nama_mk: Mapped[str] = mapped_column(Text, nullable=False)
    sks: Mapped[int] = mapped_column(Integer, nullable=False)
    semester: Mapped[int] = mapped_column(Integer, nullable=False)

    def to_dict(self) -> dict:
        """Serialisasi data matakuliah menjadi dictionary untuk JSON."""
        return {
            "id": self.id,
            "kode_mk": self.kode_mk,
            "nama_mk": self.nama_mk,
            "sks": self.sks,
            "semester": self.semester,
        }
