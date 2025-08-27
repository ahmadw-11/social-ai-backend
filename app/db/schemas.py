from pydantic import BaseModel, EmailStr, Field
from datetime import datetime
from typing import Optional

class UserCreate(BaseModel):
    email: EmailStr
    password: str
    name: str

class UserResponse(BaseModel):
    id: int
    email: EmailStr
    is_active: bool

    class Config:
        orm_mode = True

class UserLogin(BaseModel):
    email: EmailStr
    password: str

# --- NEW TOKEN Schemas ---
class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: str | None = None

# --- NEW BRAND Schemas ---
# Base schema for common brand attributes
class BrandBase(BaseModel):
    name: str = Field(..., example="My Awesome Brand", max_length=100)
    industry: str = Field(..., example="Technology", max_length=100)
    timezone: str = Field(..., example="Asia/Karachi", max_length=50) # Example timezone
    country: str = Field(..., example="Pakistan", max_length=50)
    about: Optional[str] = Field(None, example="We build innovative software solutions.", max_length=500)

# Schema for creating a brand (request body without logo file itself)
class BrandCreate(BrandBase):
    # Logo will be handled as UploadFile separately in the endpoint
    pass

# Schema for updating a brand
class BrandUpdate(BaseModel):
    name: Optional[str] = None
    industry: Optional[str] = None
    timezone: Optional[str] = None
    country: Optional[str] = None
    about: Optional[str] = None
    logo_path: Optional[str] = None

# Schema for brand response (what the API returns to the client)
class BrandResponse(BrandBase): # Renamed to BrandResponse for consistency with UserResponse
    id: int
    logo_path: Optional[str] = Field(None, example="/static/brands/logos/my_brand_logo.png", description="Public URL path to the brand logo")
    owner_id: int # The ID of the user who created this brand
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True # Enables ORM mode for Pydantic (alias for orm_mode)