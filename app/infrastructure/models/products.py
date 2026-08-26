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
    category = Column(String(100), index=True, nullable=False)
    quantity = Column(Integer, default=0, nullable=False)    
    images = Column(ARRAY(String(500)), default=list, nullable=False)
    in_stock = Column(Boolean, default=True, index=True, nullable=False)
    rating = Column(Numeric(2, 1), default=0.0, nullable=False)
    reviews_count = Column(Integer, default=0, nullable=False)   
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    cart_items = relationship(
        "CartItem",
        back_populates="product",
        cascade="all, delete-orphan",
    )

class VehicleModels(Base):
    __tablename__ = "vehicles"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    make = Column(String(100), index=True, nullable=False)
    slug = Column(String(255), unique=True, index=True, nullable=False)
    model = Column(String(100), index=True, nullable=False)
    
    year = Column(Integer, index=True, nullable=False)     
    price = Column(Numeric(12, 2), index=True, nullable=False) # Index added to handle fast price sorting
    old_price = Column(Numeric(12, 2), nullable=True)
    engine = Column(String(100), nullable=False)
    transmission = Column(String(50), nullable=False)
    fuel_type = Column(String(50), index=True, nullable=False)
    
    mileage = Column(Integer, index=True, nullable=False)  
    
    condition = Column(String(50), nullable=False)   
    colors = Column(ARRAY(String(50)), default=list, nullable=False)
    features = Column(ARRAY(Text), default=list, nullable=False)    
    images = Column(ARRAY(String(500)), default=list, nullable=False)
    rating = Column(Numeric(2, 1), default=0.0, nullable=False)  
    reviews_count = Column(Integer, default=0, nullable=False)  
    description = Column(Text, nullable=True)
    location = Column(String(255), index=True, nullable=False) # Index added for location-based searching
    in_stock = Column(Boolean, default=True, index=True, nullable=False)
    free_shipping = Column(Boolean, default=False, nullable=False) # Fixed typo: 'free_shiping' -> 'free_shipping'

    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    cart_items = relationship(
        "CartItem",
        back_populates="vehicle",
        cascade="all, delete-orphan",
    )
