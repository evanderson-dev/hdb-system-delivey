import pytest

from todo_project import app, bcrypt, db
from todo_project.models import Task, User


@pytest.fixture()
def client(tmp_path):
    app.config.update(
        TESTING=True,
        WTF_CSRF_ENABLED=False,
        SQLALCHEMY_DATABASE_URI=f"sqlite:///{tmp_path / 'test.db'}",
        SECRET_KEY="test-secret",
    )
    with app.app_context():
        db.create_all()
        yield app.test_client()
        db.session.remove()
        db.drop_all()


def register(client, username="alice", password="secret123"):
    return client.post(
        "/register",
        data={
            "username": username,
            "password": password,
            "confirm_password": password,
        },
        follow_redirects=True,
    )


def login(client, username="alice", password="secret123"):
    return client.post(
        "/login",
        data={"username": username, "password": password},
        follow_redirects=True,
    )


def test_protected_task_page_redirects_to_login(client):
    response = client.get("/all_tasks")

    assert response.status_code == 302
    assert "/login" in response.headers["Location"]


def test_user_can_register_login_create_search_and_delete_task(client):
    assert register(client).status_code == 200
    assert login(client).status_code == 200

    response = client.post(
        "/add_task",
        data={"task_name": "Finish DevSecOps report"},
        follow_redirects=True,
    )
    assert response.status_code == 200

    response = client.get("/all_tasks?q=DevSecOps")
    assert b"Finish DevSecOps report" in response.data

    task = Task.query.filter_by(content="Finish DevSecOps report").one()
    response = client.post(
        f"/all_tasks/{task.id}/delete_task",
        data={},
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert Task.query.count() == 0


def test_user_cannot_update_another_users_task(client):
    first_password = bcrypt.generate_password_hash("secret123").decode("utf-8")
    second_password = bcrypt.generate_password_hash("secret123").decode("utf-8")
    with app.app_context():
        owner = User(username="owner", password=first_password)
        intruder = User(username="intruder", password=second_password)
        db.session.add_all([owner, intruder])
        db.session.commit()
        task = Task(content="Private task", author=owner)
        db.session.add(task)
        db.session.commit()
        task_id = task.id

    login(client, username="intruder", password="secret123")
    response = client.post(
        f"/all_tasks/{task_id}/update_task",
        data={"task_name": "Tampered"},
    )

    assert response.status_code == 403
