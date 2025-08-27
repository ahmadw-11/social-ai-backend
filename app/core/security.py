# app/core/security.py
from datetime import datetime, timedelta, timezone
from typing import Optional

from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi.security import OAuth2PasswordBearer # This import is crucial
from app.core.config import settings # Assuming settings contains SECRET_KEY and ALGORITHM

# Password hashing context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# The ONE and ONLY definition of oauth2_scheme
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/token") # IMPORTANT: Absolute path with leading slash

# Algorithm for JWT
ALGORITHM = "HS256" # Or settings.ALGORITHM if it's there

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verifies a plain password against a hashed password."""
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    """Hashes a plain password."""
    return pwd_context.hash(password)

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Creates a JWT access token."""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        # Default token expiration, use settings or a fixed value
        expire = datetime.now(timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=ALGORITHM) # Use ALGORITHM or settings.ALGORITHM
    return encoded_jwt

# You might want a decode_access_token function here for completeness,
# but it's often handled directly in get_current_user
# def decode_access_token(token: str) -> Optional[str]:
#     try:
#         payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[ALGORITHM])
#         email: str = payload.get("sub")
#         if email is None:
#             return None
#         return email
#     except JWTError:
#         return None


#
# from fastapi.security import OAuth2PasswordBearer
# from passlib.context import CryptContext
# from jose import JWTError, jwt
# from app.core.config import settings
# from typing import Optional
# from datetime import datetime, timedelta, timezone
#
# pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
#
# oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/token") # Use the absolute path now, as discussed.
#
# def hash_password(password: str) -> str:
#     return pwd_context.hash(password)
#
# def verify_password(plain_password: str, hashed_password: str) -> bool:
#     return pwd_context.verify(plain_password, hashed_password)
#
# # --- JWT Token Functions ---
#
# def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
#     """
#     Creates a JWT access token.
#
#     Args:
#         data (dict): The payload to encode into the token (e.g., {"email": "user@example.com"}).
#         expires_delta (Optional[timedelta]): Optional timedelta for token expiration.
#                                             If None, uses ACCESS_TOKEN_EXPIRE_MINUTES from settings.
#
#     Returns:
#         str: The encoded JWT string.
#     """
#     to_encode = data.copy()
#     if expires_delta:
#         expire = datetime.now(timezone.utc) + expires_delta
#     else:
#         expire = datetime.now(timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
#     to_encode.update({"exp": expire}) # Add expiration time to the payload
#     encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
#     return encoded_jwt
#
# def decode_access_token(token: str):
#     """
#     Decodes a JWT access token.
#
#     Args:
#         token (str): The JWT string to decode.
#
#     Returns:
#         dict | None: The decoded payload if successful, otherwise None (if token is invalid).
#     """
#     try:
#         payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
#         return payload
#     except JWTError:
#         # This catches various JWT errors like invalid signature, expired token, etc.
#         return None