from sqlalchemy import Column, String, Numeric, Text, DateTime, ForeignKey, Boolean, JSON,Integer,ARRAY
from sqlalchemy.orm import relationship
from ...database import Base
from sqlalchemy.dialects.postgresql import UUID
import uuid
from datetime import datetime

class VehicleCategory(Base):
    __tablename__ = "vehicle_categories"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(100), nullable=False, unique=True, index=True)
    slug = Column(String(100), nullable=False, unique=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    vehicle_models = relationship("VehicleModels", back_populates="category")

class ProductCategory(Base):
    __tablename__ = "product_categories"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(100), nullable=False, unique=True, index=True)
    slug = Column(String(100), nullable=False, unique=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    products = relationship(
        "ProductModels",
        back_populates="category",
    )
