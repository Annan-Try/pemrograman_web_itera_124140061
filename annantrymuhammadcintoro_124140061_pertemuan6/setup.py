from setuptools import find_packages, setup

setup(
    name="pyramid-mahasiswa",
    version="0.1.0",
    description="RESTful API mahasiswa dan matakuliah dengan Pyramid",
    packages=find_packages(),
    include_package_data=True,
    extras_require={"test": ["Pillow>=10,<13"]},
    install_requires=[
        "pyramid>=2.0,<3.0",
        "waitress>=3.0,<4.0",
        "SQLAlchemy>=2.0,<3.0",
        "alembic>=1.13,<2.0",
        "psycopg[binary]>=3.2,<4.0",
    ],
    entry_points={
        "paste.app_factory": ["main = pyramid_mahasiswa:main"],
    },
)
