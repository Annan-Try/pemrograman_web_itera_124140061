from setuptools import find_packages, setup


setup(
    name="catalog-api",
    version="0.1.0",
    description="REST API katalog produk dengan Flask dan SQLAlchemy",
    packages=find_packages(),
    include_package_data=True,
    install_requires=[
        "Flask>=3.0,<4.0",
        "Flask-SQLAlchemy>=3.1,<4.0",
        "SQLAlchemy>=2.0,<3.0",
        "marshmallow>=3.20,<5.0",
        "alembic>=1.13,<2.0",
        "python-dotenv>=1.0,<2.0",
        "PasteDeploy>=3.1,<4.0",
        "pyramid>=2.0,<3.0",
        "waitress>=3.0,<4.0",
    ],
    extras_require={"test": ["pytest>=8.0,<9.0"]},
    entry_points={"paste.app_factory": ["main = app:main"]},
)
