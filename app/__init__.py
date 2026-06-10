import time

from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.exc import OperationalError
from config import Config

db = SQLAlchemy()


def create_app(config_class=Config):
    app = Flask(
        __name__,
        template_folder="templates",
        static_folder="../static",
    )
    app.config.from_object(config_class)

    db.init_app(app)

    with app.app_context():
        from app import routes  # noqa: F401
        app.register_blueprint(routes.bp)
        _init_db(app)

    return app


def _init_db(app, retries=15, delay=2):
    """Create tables, waiting for MySQL to accept connections.

    On the first `docker compose up`, the db container is still initializing
    when web boots, so the first connections are refused. Retry instead of
    crashing the gunicorn worker.
    """
    for attempt in range(1, retries + 1):
        try:
            db.create_all()
            return
        except OperationalError as exc:
            if attempt == retries:
                app.logger.error(
                    "Database still unreachable after %d attempts: %s", retries, exc
                )
                raise
            app.logger.warning(
                "Database not ready (attempt %d/%d) — retrying in %ds...",
                attempt, retries, delay,
            )
            time.sleep(delay)
