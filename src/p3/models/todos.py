# from typing import Optional
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import Boolean, Column, ForeignKey, Integer, String

from p3.database.db import Base


class Users(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True)
    username = Column(String, unique=True)
    first_name = Column(String)
    last_name = Column(String)
    hashed_password = Column(String)
    is_active = Column(Boolean, default=True)
    role = Column(String, default="user")
    phone_number = Column(String)


class Token(BaseModel):
    access_token: str
    token_type: str


class Todos(Base):
    __tablename__ = "todos"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String)
    description = Column(String)
    priority = Column(Integer)
    complete = Column(Boolean, default=False)
    owner_id = Column(Integer, ForeignKey("users.id"))


class UserReq(BaseModel):
    username: str
    email: str
    first_name: str
    last_name: str
    password: str
    role: str
    phone_number: str = Field(min_length=7, max_length=15)
    model_config = {
        "json_schema_extra": {
            "example": {
                "username": "memelionpro",
                "email": "memeli@email.com",
                "first_name": "memeli",
                "last_name": "black",
                "password": "12345",
                "role": "user",
                "phone_number": "800 100 1234",
            }
        }
    }


class UserResponse(BaseModel):
    id: int
    email: str
    username: str
    first_name: str
    last_name: str
    role: str
    is_active: bool
    phone_number: str | None

    model_config = ConfigDict(from_attributes=True)


class TodoReq(BaseModel):
    title: str = Field(min_length=3)
    description: str = Field(min_length=3, max_length=100)
    priority: int = Field(gt=0, lt=6)
    complete: bool
    model_config = {
        "json_schema_extra": {
            "example": {
                "title": "New Title",
                "description": "Blow their minds",
                "priority": 3,
                "complete": False,
            }
        }
    }


class PasswordChangeReq(BaseModel):
    password: str
    new_password: str = Field(min_length=6)
    
class PhoneNumberUpdateReq(BaseModel):
    password:str
    phone_number:str = Field(min_length=7, max_length=15)
