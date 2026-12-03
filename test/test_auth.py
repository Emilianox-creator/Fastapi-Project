import pytest
from fastapi import HTTPException, status
from jose import jwt

from p3.config import get_secret_key
from p3.routers.auth import bcrypt_context, get_current_user, get_db
from test.utils.utils import *

app.dependency_overrides[get_db] = override_get_db

SECRET_KEY = get_secret_key()
ALGORITHM = "HS256"

@pytest.mark.asyncio
async def test_get_current_user():
    encode = {"sub": 'username_test', "id": 1, "role": 'admin'}
    token = jwt.encode(encode, SECRET_KEY, algorithm=ALGORITHM)
    
    user = await get_current_user(token=token)
    assert user == {"username": 'username_test', "id": 1, "user_role":'admin'}
    
@pytest.mark.asyncio
async def test_get_current_user_missing_payload():
    encode = {"role": 'user'}
    token = jwt.encode(encode, SECRET_KEY, algorithm=ALGORITHM)
    
    with pytest.raises(HTTPException) as exc:
        await get_current_user(token=token)
    assert exc.value.status_code == status.HTTP_401_UNAUTHORIZED
    assert exc.value.detail == 'Could not validate the user'

    

def test_create_new_user(test_todo):
    req_user ={
        'email':"testauth@example.com",
        'username':"testuserauth",
        'first_name':"Test",
        'last_name':"UserAuth",
        'password':'testpsswd',
        'phone_number':'4491234567',
        'role': 'user'
    }
    response = client.post('/auth', json=req_user)
    assert response.status_code == status.HTTP_201_CREATED
    db = TestingSessionLocal()
    try:
        model = db.query(Users).filter(Users.username == 'testuserauth').first()
        assert model is not None
        assert model.first_name == 'Test' and model.last_name =='UserAuth'
        assert bcrypt_context.verify(req_user["password"], model.hashed_password)
    finally:
        db.close()
        
def test_create_token(test_user):
    req_from = {'username':test_user.username, 'password':'12345'}
    response = client.post("/auth/token", data=req_from)
    assert response.status_code == status.HTTP_200_OK
    payload = response.json()
    assert "access_token" in payload
    assert payload["token_type"] == "bearer"
    payload_decoded = jwt.decode(payload['access_token'], SECRET_KEY, algorithms=[ALGORITHM])
    assert payload_decoded['sub'] == test_user.username
    assert payload_decoded['id'] == test_user.id
    assert payload_decoded['role'] == test_user.role
    
    
def test_create_token_incorrect_password(test_user):
    req_from = {'username':test_user.username, 'password':'12345wrong'}
    response = client.post("/auth/token", data=req_from)
    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert response.json() == {'detail':"Could not validate the user"}