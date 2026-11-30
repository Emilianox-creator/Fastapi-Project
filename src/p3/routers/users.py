from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status  # , Path, # Query
from passlib.context import CryptContext
from sqlalchemy.orm import Session

from p3.database.db import get_db
from p3.models.todos import PasswordChangeReq, PhoneNumberUpdateReq, UserResponse, Users

from .auth import get_current_user

router = APIRouter(prefix="/users", tags=["users"])
db_dependency = Annotated[Session, Depends(get_db)]
user_dependency = Annotated[dict, Depends(get_current_user)]

bcrypt_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


@router.get("/", status_code=status.HTTP_200_OK, response_model=UserResponse)
async def get_user(user: user_dependency, db: db_dependency):
    if user is None:
        raise HTTPException(status_code=401, detail="Authentication Failed")
    current = db.query(Users).filter(Users.id == user.get("id")).first()
    if current is None:
        raise HTTPException(status_code=404, detail="User NOT found")
    return current


@router.put("/change-password", status_code=status.HTTP_200_OK)
async def change_password(
    user: user_dependency, db: db_dependency, password_req: PasswordChangeReq
):
    if user is None:
        raise HTTPException(status_code=401, detail="Authentication Failed")
    user_model = db.query(Users).filter(Users.id == user.get("id")).first()
    if user_model is None:
        raise HTTPException(status_code=404, detail="User not found")
    if not bcrypt_context.verify(password_req.password, user_model.hashed_password):
        raise HTTPException(status_code=401, detail="Incorrect Password")
    user_model.hashed_password = bcrypt_context.hash(password_req.new_password)
    db.commit()
    return {"message": "Password changed succesfuly"}

@router.put("/phone_number", status_code=status.HTTP_200_OK)
async def update_phone_number(user:user_dependency, db: db_dependency, phone_req: PhoneNumberUpdateReq):
    if user is None:
        raise HTTPException(status_code=401, detail="Authentication Failed")
    user_model = db.query(Users).filter(Users.id == user.get("id")).first()
    if user_model is None:
        raise HTTPException(status_code=404, detail="User not found")
    if not bcrypt_context.verify(phone_req.password, user_model.hashed_password):
        raise HTTPException(status_code=401, detail="Incorrect Password")
    user_model.phone_number = phone_req.phone_number
    db.commit()
    return {'message': 'Phone number added succesfully'}