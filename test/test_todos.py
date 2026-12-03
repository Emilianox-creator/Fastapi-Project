from fastapi import status

from p3.main import app
from p3.models.todos import Todos
from p3.routers.todos import get_current_user, get_db
from test.utils.utils import *

app.dependency_overrides[get_db] = override_get_db
app.dependency_overrides[get_current_user] = override_get_current_user


def test_read_all_authenticated(test_todo):
    response = client.get("/todos/")
    assert response.status_code == status.HTTP_200_OK
    assert {
        "title": test_todo.title,
        "description": test_todo.description,
        "priority": test_todo.priority,
        "complete": test_todo.complete,
        "owner_id": test_todo.owner_id,
        "id": test_todo.id,
    } in response.json()


def test_read_one_authenticated(test_todo):
    response = client.get(f"/todos/{test_todo.id}")
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {
        "title": test_todo.title,
        "description": test_todo.description,
        "priority": test_todo.priority,
        "complete": test_todo.complete,
        "owner_id": test_todo.owner_id,
        "id": test_todo.id,
    }


def test_read_one_authenticated_404(test_todo):
    response = client.get(f"/todos/{test_todo.id + 3}")
    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json() == {"detail": "Todo not found"}


def test_create_todo(test_todo):
    todo_request = {
        "title": "Learn to code V2",
        "description": "Need to learn about all you can",
        "priority": 5,
        "complete": False,
        "owner_id": 1,
    }
    response = client.post("/todos/", json=todo_request)
    assert response.status_code == status.HTTP_201_CREATED
    assert response.json() == {"body": "new todo added"}
    db = TestingSessionLocal()
    try:
        model = (
            db.query(Todos)
            .filter(
                Todos.title == todo_request["title"],
                Todos.owner_id == 1,
            )
            .first()
        )
        assert model is not None
        assert model.title == todo_request["title"]
    finally:
        db.close()


def test_update_todo(test_todo):
    todo_request = {
        "title": "Learn to code V2 UPDATED",
        "description": "Need to learn about all you can UP",
        "priority": 5,
        "complete": False,
        "owner_id": 1,
    }

    response = client.put(f"/todos/{test_todo.id}", json=todo_request)
    assert response.status_code == status.HTTP_204_NO_CONTENT

    db = TestingSessionLocal()
    try:
        model = db.query(Todos).filter(Todos.id == test_todo.id).first()
        assert model is not None
        assert model.title == todo_request["title"]
        assert model.description == todo_request["description"]
    finally:
        db.close()


def test_update_todo_404(test_todo):
    todo_request = {
        "title": "Learn to code V2 UPDATED",
        "description": "Need to learn about all you can UP",
        "priority": 5,
        "complete": False,
        "owner_id": 1,
    }

    response = client.put(f"/todos/{test_todo.id + 3}", json=todo_request)
    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json() == {"detail": "Todo not found"}


def test_delete_todo(test_todo):
    response = client.delete(f"/todos/{test_todo.id}")
    assert response.status_code == status.HTTP_204_NO_CONTENT

    db = TestingSessionLocal()
    try:
        model = db.query(Todos).filter(Todos.id == test_todo.id).first()
        assert model is None
    finally:
        db.close()


def test_delete_todo_404(test_todo):
    response = client.delete(f"/todos/{test_todo.id + 3}")
    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json() == {"detail": "Todo not found"}
