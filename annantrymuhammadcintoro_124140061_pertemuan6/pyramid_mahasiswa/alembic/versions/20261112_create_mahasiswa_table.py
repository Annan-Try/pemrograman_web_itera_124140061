"""create mahasiswa table

Revision ID: 20261112_mahasiswa
Revises:
Create Date: 2026-11-12
"""

from alembic import op
import sqlalchemy as sa

revision = "20261112_mahasiswa"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    """Membuat tabel mahasiswa beserta constraint NIM dan angkatan."""
    op.create_table(
        "mahasiswa",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("nama", sa.Text(), nullable=False),
        sa.Column("nim", sa.Text(), nullable=False),
        sa.Column("jurusan", sa.Text(), nullable=False),
        sa.Column("angkatan", sa.Integer(), nullable=False),
        sa.CheckConstraint(
            "angkatan > 0", name="ck_mahasiswa_angkatan_positive"
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("nim", name="uq_mahasiswa_nim"),
    )


def downgrade():
    """Menghapus tabel mahasiswa."""
    op.drop_table("mahasiswa")
