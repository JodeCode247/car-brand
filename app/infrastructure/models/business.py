import uuid
from datetime import datetime

from sqlalchemy import (
    Column,
    DateTime,
    String,
    Text,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from ...database import Base


class Business(Base):
    __tablename__ = "businesses"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False, index=True,unique=True)
    first_name =  Column(String(50), nullable=True)
    last_name = Column(String(50), nullable=True)
    slug = Column(String(255), nullable=False, unique=True, index=True)
    email = Column(String(255), nullable=False, unique=True, index=True)
    password = Column(String(255), nullable=False)
    phone_number = Column(String(50), nullable=True)
    description = Column(Text, nullable=True)
    logo = Column(String(500), nullable=True)
    address = Column(String(255), nullable=True)
    location = Column(String(255), nullable=True,)
    country = Column(String(100), nullable=True,)
    status = Column(String(50), nullable=False, default="active", index=True)
    role = Column(String(50), nullable=False, default="business_admin")
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    @property
    def is_active(self):
        return self.status == "active"

    members = relationship(
        "BusinessMember",
        back_populates="business",
        cascade="all, delete-orphan",
    )

    vehicles = relationship(
        "BusinessVehicle",
        back_populates="business",
        cascade="all, delete-orphan",
    )
