"""create matakuliah table

Revision ID: 20261112_matakuliah
Revises: 20261112_mahasiswa
Create Date: 2026-11-12
"""

from alembic import op
import sqlalchemy as sa

revision = "20261112_matakuliah"
down_revision = "20261112_mahasiswa"
branch_labels = None
depends_on = None


def upgrade():
    """Membuat tabel matakuliah dan constraint integritasnya."""
    op.create_table(
        "matakuliah",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("kode_mk", sa.Text(), nullable=False),
        sa.Column("nama_mk", sa.Text(), nullable=False),
        sa.Column("sks", sa.Integer(), nullable=False),
        sa.Column("semester", sa.Integer(), nullable=False),
        sa.CheckConstraint("sks > 0", name="ck_matakuliah_sks_positive"),
        sa.CheckConstraint(
            "semester > 0", name="ck_matakuliah_semester_positive"
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("kode_mk", name="uq_matakuliah_kode_mk"),
    )


def downgrade():
    """Menghapus tabel matakuliah."""
    op.drop_table("matakuliah")
