from flask import Flask

from routes.docs import docs_bp
from routes.home import home_bp
from routes.system import system_bp
from routes.users import users_bp


def register_routes(app: Flask) -> None:
    app.register_blueprint(home_bp)
    app.register_blueprint(users_bp)
    app.register_blueprint(system_bp)
    app.register_blueprint(docs_bp)
