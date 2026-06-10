import logging
import os
from logging.handlers import SysLogHandler

from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_bcrypt import Bcrypt


app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', os.urandom(32).hex())
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///site.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

login_manager = LoginManager(app)
login_manager.login_view = 'login'
login_manager.login_message_category = 'danger'

bcrypt = Bcrypt(app)


def configure_logging():
    app.logger.setLevel(logging.INFO)
    app.logger.handlers.clear()

    formatter = logging.Formatter(
        '%(asctime)s task-manager %(levelname)s %(message)s'
    )

    if os.path.exists('/dev/log'):
        handler = SysLogHandler(address='/dev/log')
    else:
        handler = logging.StreamHandler()

    handler.setFormatter(formatter)
    app.logger.addHandler(handler)


configure_logging()

# Always put Routes at end
from todo_project import routes  # noqa: E402,F401
