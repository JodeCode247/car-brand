from sqlalchemy import Column, String, Numeric, Text, DateTime, ForeignKey, Boolean, JSON,Integer,ARRAY
from sqlalchemy.orm import relationship
from ...database import Base
from sqlalchemy.dialects.postgresql import UUID
import uuid
from datetime import datetime

class ProductModels(Base):
    __tablename__ = "products"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title = Column(String(255), nullable=False)
    slug = Column(String(255), unique=True, index=True, nullable=False)
    description = Column(Text, nullable=True)    
    price = Column(Numeric(12, 2), index=True, nullable=False)
    old_price = Column(Numeric(12, 2), nullable=True)
    category_id = Column(UUID(as_uuid=True), ForeignKey("product_categories.id", ondelete="RESTRICT"), nullable=False, index=True)
    quantity = Column(Integer, default=0, nullable=False)    
    images = Column(ARRAY(String(500)), default=list, nullable=False)
    in_stock = Column(Boolean, default=True, index=True, nullable=False)
    rating = Column(Numeric(2, 1), default=0.0, nullable=False)
    reviews_count = Column(Integer, default=0, nullable=False)   
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    category = relationship("ProductCategory", back_populates="products")
    cart_items = relationship(
        "CartItem",
        back_populates="product",
        cascade="all, delete-orphan",
    )

class VehicleModels(Base):
    __tablename__ = "vehicle_models"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    category_id = Column(UUID(as_uuid=True), ForeignKey("vehicle_categories.id", ondelete="RESTRICT"), nullable=False, index=True)
    make = Column(String(100), nullable=False, index=True)
    slug = Column(String(255), unique=True, index=True, nullable=False)  # Unique slug for each vehicle model
    model = Column(String(100), nullable=False, index=True)
    year = Column(Integer, nullable=True, index=True)
    fuel_type = Column(String(50), nullable=False)
    transmission = Column(String(50), nullable=False)
    body_type = Column(String(50), nullable=True)
    engine = Column(String(100), nullable=True)
    seats = Column(Integer, nullable=True)
    doors = Column(Integer, nullable=True)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    category = relationship("VehicleCategory", back_populates="vehicle_models")

    business_vehicles = relationship(
        "BusinessVehicle",
        back_populates="vehicle_model",
        cascade="all, delete-orphan",
    )
