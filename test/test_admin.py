from fastapi import status

from p3.routers.admin import get_current_user, get_db
from test.utils.utils import *

app.dependency_overrides[get_db] = override_get_db
app.dependency_overrides[get_current_user] = override_get_current_user

def test_read_all_admin(test_todo):
    response = client.get("/admin/todo") 
    assert response.status_code == status.HTTP_200_OK
    assert {
            "title": test_todo.title,
            "description": test_todo.description,
            "priority": test_todo.priority,
            "complete": test_todo.complete,
            "owner_id": test_todo.owner_id,
            "id": test_todo.id,
        } in response.json()
    
def test_delete_todo_admin(test_todo):
    response = client.delete(f"/admin/todo/{test_todo.id}")
    assert response.status_code == status.HTTP_204_NO_CONTENT
    db = TestingSessionLocal()
    try:
        model = db.query(Todos).filter(Todos.id == test_todo.id).first()
        assert model is None
    finally:
        db.close()
        
def test_delete_todo_admin404(test_todo):
    response = client.delete(f"/admin/todo/{test_todo.id + 1}")
    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json() == {'detail':'Todo not found'}