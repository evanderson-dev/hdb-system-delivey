import os

from todo_project import app, db
from todo_project import models  # noqa: F401

if __name__ == '__main__':
    with app.app_context():
        db.create_all()

    app.run(
        debug=os.environ.get('FLASK_DEBUG', 'false').lower() == 'true',
        host=os.environ.get('FLASK_RUN_HOST', '127.0.0.1'),
        port=int(os.environ.get('FLASK_RUN_PORT', '5000')),
    )
