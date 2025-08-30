"""Intent Feed Flask application factory."""

import os

from dotenv import load_dotenv
from flask import Flask

from .models import create_db_and_tables

load_dotenv()


def create_app():
    """Create and configure the Flask application."""
    app = Flask(__name__)
    app.secret_key = os.getenv("SECRET_KEY", "dev-key-change-in-production")

    database_url = "sqlite:///./intent_feed.db"
    engine = create_db_and_tables(database_url)
    app.config["DATABASE_ENGINE"] = engine

    # Register routes
    from . import routes

    routes.register_routes(app)

    return app
