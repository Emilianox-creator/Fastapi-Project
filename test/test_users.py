from fastapi import status

from p3.routers.users import get_current_user, get_db
from test.utils.utils import *

app.dependency_overrides[get_db] = override_get_db
app.dependency_overrides[get_current_user] = override_get_current_user


def test_get_user(test_todo):
    response = client.get("/users")
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {
        "id": 1,
        "email": "test@example.com",
        "username": "testuser",
        "first_name": "Test",
        "last_name": "User",
        "role": "user",
        "is_active": True,
        "phone_number": '4491234567',
    }


def test_users_change_password(test_todo):
    req_password = {"password": '12345', "new_password": '123456'}
    response = client.put("/users/change-password", json=req_password)
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {"message": "Password changed succesfuly"}
    
def test_users_change_password_incorrect(test_todo):
    req_password = {"password": '12345A', "new_password": '123456'}
    response = client.put("/users/change-password", json=req_password)
    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert response.json() == {'detail':"Incorrect Password"}
    
def test_users_phone_number(test_todo):
    req_phone_number = {"password": '12345', "phone_number": '4490001111'}
    response = client.put("/users/phone_number", json=req_phone_number)
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {'message': 'Phone number added succesfully'}
    db = TestingSessionLocal()
    try:
        model = db.query(Users).filter(Users.id == 1).first()
        assert model is not None
        assert model.phone_number == "4490001111"
    finally:
        db.close()
    
def test_users_phone_number_incorrectPSW(test_todo):
    req_phone_number = {"password": '12345A', "phone_number": '4490001111'}
    response = client.put("/users/phone_number", json=req_phone_number)
    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert response.json() == {'detail':"Incorrect Password"}

