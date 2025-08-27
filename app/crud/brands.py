# app/crud/brands.py
from sqlalchemy.ext.asyncio import AsyncSession # NEW: Import AsyncSession
from sqlalchemy import select # NEW: Import select for async queries
from typing import Optional, List

from app.models.brand import Brand as BrandModel # Import the SQLAlchemy ORM Brand model
from app.db.schemas import BrandCreate # Import the Pydantic schema for creating brands
from app.db import schemas

async def get_brand_by_name(db: AsyncSession, name: str) -> Optional[BrandModel]:
    """
    Asynchronously retrieves a brand by its name from the database.
    Returns the BrandModel instance if found, otherwise None.
    """
    # Use await db.execute(select(Model).filter(...)) for async queries
    result = await db.execute(select(BrandModel).filter(BrandModel.name == name))
    return result.scalar_one_or_none() # Gets a single result or None

async def create_brand(db: AsyncSession, brand_in: BrandCreate, owner_id: int, logo_path: Optional[str] = None) -> BrandModel:
    """
    Asynchronously creates a new brand record in the database.

    Args:
        db (AsyncSession): The database session.
        brand_in (BrandCreate): Pydantic model containing brand creation data.
        owner_id (int): The ID of the user creating the brand (foreign key).
        logo_path (Optional[str]): The public URL path where the logo is stored.

    Returns:
        BrandModel: The newly created Brand ORM object.
    """
    db_brand = BrandModel(
        name=brand_in.name,
        industry=brand_in.industry,
        timezone=brand_in.timezone,
        country=brand_in.country,
        about=brand_in.about,
        logo_path=logo_path, # Store the public path to the logo
        owner_id=owner_id    # Associate with the creator
    )
    db.add(db_brand)      # Add the new brand object to the session
    await db.commit()     # Asynchronously commit the transaction to the database
    await db.refresh(db_brand) # Asynchronously refresh the object to get its ID and generated fields
    return db_brand

# You can add more asynchronous CRUD functions here as needed, e.g.:
async def get_brand(db: AsyncSession, brand_id: int) -> Optional[BrandModel]:
    result = await db.execute(select(BrandModel).filter(BrandModel.id == brand_id))
    return result.scalar_one_or_none()

async def get_brands_by_owner_id(db: AsyncSession, owner_id: int) -> List[BrandModel]:
    result = await db.execute(
        select(BrandModel).filter(BrandModel.owner_id == owner_id)
    )
    return result.scalars().all()


async def update_brand(db: AsyncSession, brand_id: int, brand_update: schemas.BrandUpdate):
    db_brand = await get_brand(db, brand_id)
    if not db_brand:
        return None

    update_data = brand_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_brand, key, value)

    await db.commit()
    await db.refresh(db_brand)
    return db_brand


async def delete_brand(db: AsyncSession, brand_id: int):
    db_brand = await get_brand(db, brand_id)
    if not db_brand:
        return None

    await db.delete(db_brand)
    await db.commit()
    return db_brand