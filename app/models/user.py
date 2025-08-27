from sqlalchemy import Column, Integer, String, Boolean
from sqlalchemy.orm import relationship
from app.db.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    name = Column(String, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    # This 'brands' property will be a list of Brand objects associated with this user.
    # 'back_populates="owner"' links this to the 'owner' relationship defined in the Brand model.
    brands = relationship("Brand", back_populates="owner")
