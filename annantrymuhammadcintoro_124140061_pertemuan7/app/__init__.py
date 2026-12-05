import os

from dotenv import load_dotenv
from flask import Flask, jsonify
from sqlalchemy import Engine, event
from sqlalchemy.exc import IntegrityError
from werkzeug.exceptions import HTTPException

from app.extensions import db

load_dotenv()


@event.listens_for(Engine, "connect")
def enable_sqlite_foreign_keys(connection, _record):
    if connection.__class__.__module__ == "sqlite3":
        cursor = connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_mapping(
        SQLALCHEMY_DATABASE_URI=os.environ.get("DATABASE_URL", "sqlite:///catalog.db"),
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        JSON_SORT_KEYS=False,
    )
    if test_config:
        app.config.update(test_config)

    db.init_app(app)

    from app import models  # noqa: F401
    from app.routes import api

    app.register_blueprint(api, url_prefix="/api")

    @app.errorhandler(HTTPException)
    def handle_http_error(error):
        return jsonify(error={"message": error.description}), error.code

    @app.errorhandler(IntegrityError)
    def handle_integrity_error(_error):
        db.session.rollback()
        return jsonify(error={"message": "Operasi melanggar integritas data"}), 409

    @app.teardown_appcontext
    def cleanup_session(_exception=None):
        db.session.remove()

    return app


def main(global_config=None, **settings):
    return create_app(settings)
