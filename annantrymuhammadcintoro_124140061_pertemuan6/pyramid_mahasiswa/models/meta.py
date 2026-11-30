"""Base declarative dan metadata untuk model ORM aplikasi."""

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """Base declarative untuk semua model SQLAlchemy."""
