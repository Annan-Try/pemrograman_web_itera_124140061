"""Konfigurasi aplikasi Pyramid untuk API manajemen matakuliah."""

import os

from pyramid.config import Configurator
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker


def main(global_config, **settings):
    """Membuat aplikasi Pyramid dan menghubungkannya dengan database."""
    database_url = os.environ.get(
        "DATABASE_URL",
        settings.get(
            "sqlalchemy.url",
            "postgresql+psycopg://postgres:postgres@localhost:5432/pyramid_mahasiswa",
        ),
    )
    engine = create_engine(database_url, pool_pre_ping=True)
    session_factory = sessionmaker(bind=engine, expire_on_commit=False)

    with Configurator(settings=settings) as config:
        config.registry.db_session_factory = session_factory
        config.include("pyramid_mahasiswa.routes")
        config.scan("pyramid_mahasiswa.views")

    return config.make_wsgi_app()
