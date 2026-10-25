from flask import Flask
from .database import init_db, close_db

def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)

    if test_config is None:
        app.config.from_mapping(DATABASE="choreturn.db")
    else:
        app.config.update(test_config)

    app.teardown_appcontext(close_db)

    with app.app_context():
        init_db()

    from .routes.pages import pages
    from .routes.api import api
    app.register_blueprint(pages)
    app.register_blueprint(api, url_prefix="/api")
    return app
