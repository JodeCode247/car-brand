import uuid
from datetime import datetime

from sqlalchemy import (
    Column,Numeric,Integer,Boolean,Text,
    DateTime,
    ForeignKey,
    String,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from ...database import Base


class BusinessVehicle(Base):
    __tablename__ = "business_vehicles"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    business_id = Column(UUID(as_uuid=True), ForeignKey("businesses.id", ondelete="CASCADE"), nullable=False, index=True)
    vehicle_id = Column(UUID(as_uuid=True), ForeignKey("vehicle_models.id", ondelete="CASCADE"), nullable=False, index=True)
    created_by_id = Column(UUID(as_uuid=True), ForeignKey("business_members.id", ondelete="SET NULL"), nullable=True, index=True)
    name = Column(String(255), nullable=False)
    year = Column(Integer, nullable=True)
    price = Column(Numeric(15, 2), nullable=False)
    mileage = Column(Integer, nullable=True)
    color = Column(String(50), nullable=True)
    condition = Column(String(50), nullable=False, default="new")
    description = Column(Text, nullable=True)
    vin = Column(String(50), nullable=True)
    discount = Column(Numeric(5, 2), nullable=True)

    status = Column(String(50), nullable=False, default="available", index=True)
    is_featured = Column(Boolean, nullable=False, default=False)
    published = Column(Boolean, nullable=False, default=False)

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    sold_at = Column(DateTime, nullable=True)

    business = relationship(
        "Business",
        back_populates="vehicles",
    )

    vehicle_model = relationship(
        "VehicleModels",
        back_populates="business_vehicles",
    )

    created_by = relationship(
        "BusinessMember",
        back_populates="vehicles",
    )

    images = relationship(
        "VehicleImage",
        back_populates="vehicle",
        cascade="all, delete-orphan",
    )

    cart_items = relationship("CartItem", back_populates="business_vehicle")

