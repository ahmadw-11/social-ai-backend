# app/services/auth.py
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from app.crud import users as crud_users
from app.core import security # Import the security module
from app.models import user as models_user # Assuming you have a user model here

async def authenticate_user(db: AsyncSession, email: str, password: str) -> Optional[models_user.User]:
    """
    Authenticates a user by email and password.
    """
    user = await crud_users.get_user_by_email(db, email)
    if not user or not security.verify_password(password, user.hashed_password):
        return None
    return user

#
# from datetime import datetime, timedelta
# from typing import Optional
#
# from jose import JWTError, jwt
# from passlib.context import CryptContext
# from fastapi import Depends, HTTPException, status
# from fastapi.security import OAuth2PasswordBearer
# from sqlalchemy.ext.asyncio import AsyncSession
#
# from app.db import schemas
# from app.db.database import get_db
# from app.crud import users as crud_users
# from app.core.config import settings
#
# pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
#
# oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/token")
#
#
# def verify_password(plain_password, hashed_password):
#     return pwd_context.verify(plain_password, hashed_password)
#
#
# def get_password_hash(password):
#     return pwd_context.hash(password)
#
#
# def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
#     to_encode = data.copy()
#     expire = datetime.utcnow() + (expires_delta or timedelta(minutes=15))
#     to_encode.update({"exp": expire})
#     encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
#     return encoded_jwt
#
#
# async def authenticate_user(db: AsyncSession, email: str, password: str):
#     user = await crud_users.get_user_by_email(db, email)
#     if not user or not verify_password(password, user.hashed_password):
#         return None
#     return user
#
#
# async def get_current_user(token: str = Depends(oauth2_scheme), db: AsyncSession = Depends(get_db)):
#     credentials_exception = HTTPException(
#         status_code=status.HTTP_401_UNAUTHORIZED,
#         detail="Could not validate credentials",
#         headers={"WWW-Authenticate": "Bearer"},
#     )
#     try:
#         payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
#         email: str = payload.get("sub")
#         if email is None:
#             raise credentials_exception
#     except JWTError:
#         raise credentials_exception
#     user = await crud_users.get_user_by_email(db, email)
#     if user is None:
#         raise credentials_exception
#     return user
