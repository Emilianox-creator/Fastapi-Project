from fastapi import status
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from p3.config import DATABASE_URL_TEST
from p3.database.db import Base
from p3.main import app
from p3.routers.todos import get_current_user, get_db

if not DATABASE_URL_TEST:
    raise RuntimeError("Set DATABASE_URL_TEST to a dedicated test database.")

engine = create_engine(DATABASE_URL_TEST)


TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


def override_get_current_user():
    return {"username": "memelion", "id": 1, "role": "admin"}


app.dependency_overrides[get_db] = override_get_db
app.dependency_overrides[get_current_user] = override_get_current_user

client = TestClient(app)


def test_read_all_authenticated():
    response = client.get("/todos/")
    assert response.status_code == status.HTTP_200_OK
