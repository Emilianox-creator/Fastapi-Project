from datetime import datetime, timedelta, timezone
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy.orm import Session

from p3.config import get_secret_key
from p3.database.db import get_db
from p3.models.todos import Token, UserReq, Users

router = APIRouter(prefix="/auth", tags=["Auth"])

SECRET_KEY = get_secret_key()
ALGORITHM = "HS256"

bcrypt_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

oauth2_bearer = OAuth2PasswordBearer(tokenUrl="auth/token")

db_dependency = Annotated[Session, Depends(get_db)]


def autenticate_user(username: str, password: str, db):
    user = db.query(Users).filter(Users.username == username).first()
    if not user:
        return False
    return user if bcrypt_context.verify(password, user.hashed_password) else False


def create_access_token(
    username: str, user_id: int, role: str, expires_delta: timedelta
):
    encode = {"sub": username, "id": user_id, "role": role}
    expires = datetime.now(timezone.utc) + expires_delta
    encode.update({"exp": expires})
    return jwt.encode(encode, SECRET_KEY, algorithm=ALGORITHM)


async def get_current_user(token: Annotated[str, Depends(oauth2_bearer)]):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        user_id: int = payload.get("id")
        role : str = payload.get("role")
        if username is None or user_id is None:
            raise HTTPException(status_code=401, detail="Could not validate the user")
        return {"username": username, "id": user_id, "user_role":role}
    except JWTError:
        raise HTTPException(status_code=401, detail="Could not validate the user")


@router.post("/", status_code=status.HTTP_201_CREATED)
async def create_user(db: db_dependency, new_user_req: UserReq):
    user_model = Users(
        email=new_user_req.email,
        username=new_user_req.username,
        first_name=new_user_req.first_name,
        last_name=new_user_req.last_name,
        role=new_user_req.role,
        hashed_password=bcrypt_context.hash(new_user_req.password),
        is_active=True,
        phone_number = new_user_req.phone_number,
    )
    db.add(user_model)
    db.commit()


@router.post("/token", status_code=status.HTTP_200_OK, response_model=Token)
async def login_for_acces_token(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()], db: db_dependency
):
    user = autenticate_user(form_data.username, form_data.password, db)
    if not user:
        raise HTTPException(status_code=401, detail="Could not validate the user")
    token = create_access_token(user.username, user.id, user.role, timedelta(minutes=30))
    return {"access_token": token, "token_type": "bearer"}
