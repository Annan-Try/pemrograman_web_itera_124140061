from marshmallow import Schema, fields, validate


class CategoryInputSchema(Schema):
    name = fields.String(required=True, validate=validate.Length(min=1, max=80))
    description = fields.String(allow_none=True, validate=validate.Length(max=255))


class CategorySchema(Schema):
    id = fields.Integer(dump_only=True)
    name = fields.String(required=True)
    description = fields.String(allow_none=True)
    created_at = fields.DateTime(dump_only=True)


class ProductInputSchema(Schema):
    name = fields.String(required=True, validate=validate.Length(min=1, max=120))
    sku = fields.String(required=True, validate=validate.Length(min=1, max=40))
    price = fields.Float(required=True, validate=validate.Range(min=0.01))
    stock = fields.Integer(required=True, validate=validate.Range(min=0))
    category_id = fields.Integer(required=True, validate=validate.Range(min=1))


class ProductSchema(Schema):
    id = fields.Integer(dump_only=True)
    name = fields.String(required=True)
    sku = fields.String(required=True)
    price = fields.Float(required=True)
    stock = fields.Integer(required=True)
    category_id = fields.Integer(required=True)
    category = fields.Nested(CategorySchema, dump_only=True)
    created_at = fields.DateTime(dump_only=True)


category_input_schema = CategoryInputSchema()
category_schema = CategorySchema()
categories_schema = CategorySchema(many=True)
product_input_schema = ProductInputSchema()
product_schema = ProductSchema()
products_schema = ProductSchema(many=True)
