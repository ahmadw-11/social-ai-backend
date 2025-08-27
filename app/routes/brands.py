# app/routes/brands.py
import os
import shutil
from typing import Annotated, Optional, List  # For type hints with Depends, File, Form
from uuid import uuid4  # For generating unique filenames

from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from sqlalchemy.ext.asyncio import AsyncSession  # Use AsyncSession for DB operations
from app.dependencies import get_db, get_current_user, ensure_logo_directory_exists  # Your new dependencies
from app.db.schemas import BrandCreate, BrandResponse  # Your Pydantic schemas for brands
from app.db import schemas
from app.crud import brands as crud_brands  # Your new asynchronous CRUD operations for brands
from app.models.user import User as UserModel  # Import User model for type hinting the authenticated user
from app.core.config import settings  # Your application settings for paths

router = APIRouter(
    prefix="/brands",  # Base path for all endpoints in this router (e.g., /brands/new)
    tags=["Brands"],  # Tag for grouping in Swagger UI
    # Apply get_db to all routes in this router. get_current_user will be applied per endpoint.
    dependencies=[Depends(get_db)]
)

@router.post(
    "/",
    response_model=BrandResponse,  # The Pydantic model for the successful response
    status_code=status.HTTP_201_CREATED,  # HTTP status code for successful creation
    summary="Create a New Brand",  # Short description for Swagger UI
    description="Allows an authenticated user to create a new brand, including uploading a logo. The brand name must be unique.",
    # Detailed description for Swagger UI
    response_description="The newly created brand's details, including its public logo URL."
    # Description of the response in Swagger UI
)
async def create_brand(
        # Use Form() for regular text fields when also expecting UploadFile.
        # Annotated provides clearer type hints and metadata for FastAPI.
        name: Annotated[str, Form(..., max_length=100, description="Unique name of the brand")],
        industry: Annotated[str, Form(..., max_length=100, description="Industry the brand operates in")],
        timezone: Annotated[str, Form(..., max_length=50, description="Timezone (e.g., 'Asia/Karachi')")],
        country: Annotated[str, Form(..., max_length=50, description="Country of the brand's main operation")],
        # Use File() for handling file uploads (e.g., for the logo)
        logo: Annotated[UploadFile, File(..., description="Brand logo image file (e.g., PNG, JPEG, GIF)")],
        # Dependency to get the current authenticated user from the JWT token
        current_user: Annotated[UserModel, Depends(get_current_user)],
        about: Annotated[Optional[str], Form(description="Optional description about the brand")] = None,
        # Form(None) indicates optional

        # Dependency to get an asynchronous database session
        db: AsyncSession = Depends(get_db)
):
    """
    Handles the creation of a new brand.

    Steps:
    1. Validates input data.
    2. Checks for existing brand with the same name.
    3. Validates the uploaded logo file type.
    4. Generates a unique filename and saves the logo to disk.
    5. Stores brand details and logo path in the database.
    6. Associates the brand with the creating user.
    """

    # 1. Check if a brand with this name already exists
    existing_brand = await crud_brands.get_brand_by_name(db, name)
    if existing_brand:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Brand with this name already exists."
        )

    # 2. Validate logo file type
    allowed_image_types = ["image/jpeg", "image/png", "image/gif"]
    if logo.content_type not in allowed_image_types:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid logo file type: {logo.content_type}. Only JPEG, PNG, GIF are allowed."
        )

    # 3. Generate a unique filename and paths for the logo
    file_extension = logo.filename.split(".")[-1] if "." in logo.filename else "png"
    unique_filename = f"{uuid4()}.{file_extension}"

    # Full path on the server's filesystem where the file will be saved
    file_path_on_server = os.path.join(settings.BRAND_LOGO_STORAGE_DIR, unique_filename)

    # Public URL path that will be stored in the database and returned to the client
    # This URL should be accessible by the frontend (e.g., via Nginx static file serving)
    public_logo_url_path = f"{settings.STATIC_URL_PREFIX}/brands/logos/{unique_filename}"

    # 4. Save the logo file to disk
    try:
        # Use shutil.copyfileobj for efficient copying from UploadFile's file-like object
        with open(file_path_on_server, "wb") as buffer:
            shutil.copyfileobj(logo.file, buffer)
    except Exception as e:
        # Log the error for server-side debugging
        print(f"ERROR: Could not save logo file to {file_path_on_server}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to save logo file. Please try again."
        )

    # 5. Create the brand in the database using the CRUD function
    # Pass the form data and the owner_id (from the authenticated user)
    brand_data_for_crud = BrandCreate(
        name=name,
        industry=industry,
        timezone=timezone,
        country=country,
        about=about
    )
    db_brand = await crud_brands.create_brand(
        db,
        brand_data_for_crud,
        owner_id=current_user.id,  # Associate with the authenticated user's ID
        logo_path=public_logo_url_path  # Store the public URL path
    )

    return db_brand

# Endpoint to get a single brand by ID
@router.get("/{brand_id}", response_model=schemas.BrandResponse)
async def get_brand(
    brand_id: int,
    current_user: Annotated[UserModel, Depends(get_current_user)],
    db: AsyncSession = Depends(get_db)
):
    db_brand = await crud_brands.get_brand(db, brand_id)
    if not db_brand or db_brand.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Brand not found or you do not have access to it"
        )
    return db_brand

# Endpoint to get all brands for the current user
@router.get("/", response_model=List[schemas.BrandResponse])
async def get_brands_for_user(
    current_user: Annotated[UserModel, Depends(get_current_user)],
    db: AsyncSession = Depends(get_db)
):
    brands = await crud_brands.get_brands_by_owner_id(db, owner_id=current_user.id)
    return brands


# Endpoint to update an existing brand
@router.put("/{brand_id}", response_model=schemas.BrandResponse)
async def update_brand(
        brand_id: int,
        brand_update: schemas.BrandUpdate,
        current_user: Annotated[UserModel, Depends(get_current_user)],
        db: AsyncSession = Depends(get_db)
):
    db_brand = await crud_brands.get_brand(db, brand_id)
    if not db_brand or db_brand.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Brand not found or you do not have access to it"
        )

    updated_brand = await crud_brands.update_brand(db, brand_id, brand_update)
    return updated_brand

# Endpoint to delete a brand
@router.delete("/{brand_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_brand(
        brand_id: int,
        current_user: Annotated[UserModel, Depends(get_current_user)],
        db: AsyncSession = Depends(get_db)
):
    db_brand = await crud_brands.get_brand(db, brand_id)
    if not db_brand or db_brand.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Brand not found or you do not have access to it"
        )

    await crud_brands.delete_brand(db, brand_id)
    return {"message": "Brand deleted successfully"}