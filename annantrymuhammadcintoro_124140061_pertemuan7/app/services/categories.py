from sqlalchemy import select
from werkzeug.exceptions import NotFound

from app.extensions import db
from app.models import Category


def list_categories():
    return db.session.scalars(select(Category).order_by(Category.id)).all()


def get_category(category_id):
    category = db.session.get(Category, category_id)
    if category is None:
        raise NotFound("Kategori tidak ditemukan")
    return category


def create_category(data):
    category = Category(**data)
    db.session.add(category)
    db.session.commit()
    return category


def update_category(category_id, data):
    category = get_category(category_id)
    for key, value in data.items():
        setattr(category, key, value)
    db.session.commit()
    return category


def delete_category(category_id):
    category = get_category(category_id)
    db.session.delete(category)
    db.session.commit()
