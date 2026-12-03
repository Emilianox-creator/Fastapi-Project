import pytest
from fastapi.testclient import TestClient
from passlib.context import CryptContext
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from p3.config import DATABASE_URL_TEST
from p3.database.db import Base
from p3.main import app
from p3.models.todos import Todos, Users

if not DATABASE_URL_TEST:
    raise RuntimeError("Set DATABASE_URL_TEST to a dedicated test database.")


engine = create_engine(DATABASE_URL_TEST)

TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(bind=engine)

bcrypt_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


def override_get_current_user():
    return {"username": "memelion", "id": 1, "user_role": "admin"}


client = TestClient(app)

@pytest.fixture
def test_user():
    db = TestingSessionLocal()
    try:
        user = db.get(Users, 1)
        if user is None:
            user = Users(
                id=1,
                email="test@example.com",
                username="testuser",
                first_name="Test",
                last_name="User",
                hashed_password=bcrypt_context.hash("12345"),
                phone_number="4491234567",
            )
            db.add(user)
            db.commit()
            db.refresh(user)
        yield user
    finally:
        db.rollback()
        with engine.connect() as connection:
            connection.execute(text("DELETE FROM todos"))
            connection.execute(text("DELETE FROM users"))
            connection.commit()
        db.close()

@pytest.fixture
def test_todo(test_user):
    db = TestingSessionLocal()
    try:
        todo = Todos(
            title="Learn to code",
            description="Need to learn about all you can",
            priority=5,
            complete=False,
            owner_id=test_user.id,
        )
        db.add(todo)
        db.commit()
        db.refresh(todo)
        yield todo
    finally:
        try:
            db.rollback()
            with engine.connect() as connection:
                connection.execute(text("DELETE FROM todos"))
                connection.commit()
        finally:
            db.close()
