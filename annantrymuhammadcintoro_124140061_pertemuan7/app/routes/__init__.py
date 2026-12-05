from flask import Blueprint, jsonify, request
from marshmallow import ValidationError

from app.schemas import (
    categories_schema,
    category_input_schema,
    category_schema,
    product_input_schema,
    product_schema,
    products_schema,
)
from app.services import categories, products

api = Blueprint("api", __name__)


def load_json(schema):
    try:
        return schema.load(request.get_json(silent=True))
    except ValidationError as error:
        return jsonify(error={"message": "Data tidak valid", "details": error.messages}), 400


@api.get("/categories")
def list_categories():
    return jsonify(data=categories_schema.dump(categories.list_categories()))


@api.get("/categories/<int:category_id>")
def get_category(category_id):
    return jsonify(data=category_schema.dump(categories.get_category(category_id)))


@api.post("/categories")
def create_category():
    data = load_json(category_input_schema)
    if isinstance(data, tuple):
        return data
    category = categories.create_category(data)
    return jsonify(data=category_schema.dump(category)), 201


@api.put("/categories/<int:category_id>")
def update_category(category_id):
    data = load_json(category_input_schema)
    if isinstance(data, tuple):
        return data
    category = categories.update_category(category_id, data)
    return jsonify(data=category_schema.dump(category))


@api.delete("/categories/<int:category_id>")
def delete_category(category_id):
    categories.delete_category(category_id)
    return "", 204


@api.get("/products")
def list_products():
    return jsonify(data=products_schema.dump(products.list_products()))


@api.get("/products/<int:product_id>")
def get_product(product_id):
    return jsonify(data=product_schema.dump(products.get_product(product_id)))


@api.post("/products")
def create_product():
    data = load_json(product_input_schema)
    if isinstance(data, tuple):
        return data
    product = products.create_product(data)
    return jsonify(data=product_schema.dump(product)), 201


@api.put("/products/<int:product_id>")
def update_product(product_id):
    data = load_json(product_input_schema)
    if isinstance(data, tuple):
        return data
    product = products.update_product(product_id, data)
    return jsonify(data=product_schema.dump(product))


@api.delete("/products/<int:product_id>")
def delete_product(product_id):
    products.delete_product(product_id)
    return "", 204
