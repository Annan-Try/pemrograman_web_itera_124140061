"""Seed data awal mahasiswa dan matakuliah secara idempotent."""

import os

from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from pyramid_mahasiswa.models import Mahasiswa, Matakuliah

DEFAULT_DATABASE_URL = (
    "postgresql+psycopg://postgres:postgres@localhost:5432/pyramid_mahasiswa"
)
INITIAL_STUDENTS = [
    {
        "nama": "Annan Try Muhammad Cintoro",
        "nim": "124140061",
        "jurusan": "Teknik Informatika",
        "angkatan": 2024,
    },
    {
        "nama": "Siti Aminah",
        "nim": "124140062",
        "jurusan": "Teknik Informatika",
        "angkatan": 2024,
    },
    {
        "nama": "Budi Santoso",
        "nim": "124140063",
        "jurusan": "Teknik Informatika",
        "angkatan": 2024,
    },
]
INITIAL_COURSES = [
    {
        "kode_mk": "IF2110",
        "nama_mk": "Pemrograman Web",
        "sks": 3,
        "semester": 4,
    },
    {
        "kode_mk": "IF2120",
        "nama_mk": "Basis Data",
        "sks": 3,
        "semester": 4,
    },
    {
        "kode_mk": "IF3140",
        "nama_mk": "Rekayasa Perangkat Lunak",
        "sks": 3,
        "semester": 5,
    },
]


def _seed_records(session, model, records, key):
    """Menambahkan record yang belum ada berdasarkan key unik."""
    added_count = 0
    for record_data in records:
        existing = session.scalar(
            select(model).where(getattr(model, key) == record_data[key])
        )
        if existing is None:
            session.add(model(**record_data))
            added_count += 1
    return added_count


def main():
    """Memasukkan data awal tanpa menduplikasi NIM atau kode matakuliah."""
    database_url = os.environ.get("DATABASE_URL", DEFAULT_DATABASE_URL)
    engine = create_engine(database_url, pool_pre_ping=True)

    with Session(engine) as session:
        student_count = _seed_records(
            session, Mahasiswa, INITIAL_STUDENTS, "nim"
        )
        course_count = _seed_records(
            session, Matakuliah, INITIAL_COURSES, "kode_mk"
        )
        session.commit()

    engine.dispose()
    print(
        "Seeding selesai: "
        f"{student_count} mahasiswa dan {course_count} matakuliah ditambahkan."
    )


if __name__ == "__main__":
    main()
