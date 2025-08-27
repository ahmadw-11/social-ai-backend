# app/dependencies.py
import os
from typing import Annotated
from fastapi.security import OAuth2PasswordBearer
from fastapi import Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession  # NEW: Use AsyncSession
from sqlalchemy import select  # NEW: Import select for async queries
from jose import JWTError, jwt
from app.db.database import get_db  # Your existing database session dependency
from app.models.user import User  # Your SQLAlchemy ORM User model
from app.db.schemas import TokenData  # Your Pydantic TokenData schema
# from app.core.security import decode_access_token  # The JWT decoder we added earlier
from app.core.config import settings  # Your application settings
from app.core.security import oauth2_scheme
from app.crud import users as crud_users

# OAuth2Bearer scheme for handling "Authorization: Bearer <token>" headers
# The tokenUrl should point to your authentication endpoint that issues tokens (e.g., /token)


async def get_current_user(token: Annotated[str, Depends(oauth2_scheme)], db: AsyncSession = Depends(get_db)):
    """
    FastAPI dependency to get the current authenticated user.
    It validates the JWT token and fetches the corresponding user from the database.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )


    try:
        # Decode the JWT token
        # payload = decode_access_token(token)
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        print(f"DEBUG: Token decoded successfully. Payload is '{payload}'.")
        if payload is None:
            print("DEBUG: JWT payload 'sub' claim is missing.")
            raise credentials_exception

        # Extract email from payload and validate
        email: str = payload.get("email")
        print(f"DEBUG: Token decoded successfully. User email is '{email}'.")
        if email is None:
            print(f"DEBUG: Token decoded successfully. User email is None.")
            raise credentials_exception
    except JWTError:
        raise credentials_exception

    # token_data = TokenData(email=email)
    # # Fetch the user from the database asynchronously
    # # Use await db.execute(select(User).filter(...)) for async queries
    # result = await db.execute(select(User).filter(User.email == token_data.email))
    # user = result.scalar_one_or_none()  # Get the single user object or None
    # if user is None:
    #     raise credentials_exception
    # # Check if the user is active
    # if not user.is_active:
    #     raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Inactive user")
    #
    # return user

    user = await crud_users.get_user_by_email(db, email)
    if user is None:
        print(f"DEBUG: User with email '{email}' was NOT found in the database.")
        raise credentials_exception

    return user

def ensure_logo_directory_exists():
    """
    Ensures that the directory specified for storing brand logos exists.
    This function should be called on application startup.
    """
    os.makedirs(settings.BRAND_LOGO_STORAGE_DIR, exist_ok=True)
    print(f"Ensured brand logo directory exists: {settings.BRAND_LOGO_STORAGE_DIR}")