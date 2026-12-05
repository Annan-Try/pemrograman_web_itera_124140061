from sqlalchemy import select
from werkzeug.exceptions import NotFound

from app.extensions import db
from app.models import Category, Product


def list_products():
    return db.session.scalars(select(Product).order_by(Product.id)).all()


def get_product(product_id):
    product = db.session.get(Product, product_id)
    if product is None:
        raise NotFound("Produk tidak ditemukan")
    return product


def ensure_category_exists(category_id):
    if db.session.get(Category, category_id) is None:
        raise NotFound("Kategori tidak ditemukan")


def create_product(data):
    ensure_category_exists(data["category_id"])
    product = Product(**data)
    db.session.add(product)
    db.session.commit()
    return product


def update_product(product_id, data):
    product = get_product(product_id)
    ensure_category_exists(data["category_id"])
    for key, value in data.items():
        setattr(product, key, value)
    db.session.commit()
    return product


def delete_product(product_id):
    product = get_product(product_id)
    db.session.delete(product)
    db.session.commit()
