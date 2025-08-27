# app/models/brand.py
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship # NEW: Import relationship
from sqlalchemy.sql import func # NEW: Import func for timestamps

from app.db.database import Base # Ensure this import path is correct for your Base

class Brand(Base):
    __tablename__ = "brands"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True, nullable=False)
    industry = Column(String, nullable=False)
    timezone = Column(String, nullable=False)
    country = Column(String, nullable=False)
    about = Column(String, nullable=True) # 'about' is often optional
    logo_path = Column(String, nullable=True) # Stores the URL/path to the uploaded logo

    # Timestamps for creation and last update
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now()) # Automatically updates on record change

    # Foreign key to link this brand to the user who created it
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    # Define the relationship to the User model
    # 'owner' is the attribute on the Brand object to access the User object
    # 'back_populates="brands"' ensures the 'brands' attribute on the User object works correctly
    owner = relationship("User", back_populates="brands")