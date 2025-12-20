import json
import pytest

from server import app
from modules.config.database import db
from modules.task.internal.task_model import Task
from modules.comment.internal.comment_model import Comment


@pytest.fixture
def client():
    """
    Creates a test client and resets DB before each test
    """
    app.config["TESTING"] = True

    with app.test_client() as client:
        with app.app_context():
            db.create_all()
        yield client
        with app.app_context():
            db.session.remove()
            db.drop_all()


def create_task():
    """
    Helper function to create a task directly in DB
    """
    task = Task(title="Test Task")
    db.session.add(task)
    db.session.commit()
    return task


def test_create_comment(client):
    task = create_task()

    response = client.post(
        f"/api/tasks/{task.id}/comments",
        data=json.dumps({"content": "This is a test comment"}),
        content_type="application/json",
    )

    assert response.status_code == 201
    data = response.get_json()
    assert data["content"] == "This is a test comment"
    assert data["task_id"] == task.id


def test_get_comments_for_task(client):
    task = create_task()

    comment = Comment(task_id=task.id, content="Existing comment")
    db.session.add(comment)
    db.session.commit()

    response = client.get(f"/api/tasks/{task.id}/comments")

    assert response.status_code == 200
    data = response.get_json()
    assert len(data) == 1
    assert data[0]["content"] == "Existing comment"


def test_update_comment(client):
    task = create_task()

    comment = Comment(task_id=task.id, content="Old content")
    db.session.add(comment)
    db.session.commit()

    response = client.put(
        f"/api/comments/{comment.id}",
        data=json.dumps({"content": "Updated content"}),
        content_type="application/json",
    )

    assert response.status_code == 200
    data = response.get_json()
    assert data["content"] == "Updated content"


def test_delete_comment(client):
    task = create_task()

    comment = Comment(task_id=task.id, content="To be deleted")
    db.session.add(comment)
    db.session.commit()

    response = client.delete(f"/api/comments/{comment.id}")

    assert response.status_code == 200
    assert Comment.query.get(comment.id) is None


def test_create_comment_for_invalid_task(client):
    response = client.post(
        "/api/tasks/999/comments",
        data=json.dumps({"content": "Invalid task"}),
        content_type="application/json",
    )

    assert response.status_code == 404
