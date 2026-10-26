import uuid
from datetime import datetime

from sqlalchemy import (
    Column,
    DateTime,
    ForeignKey,
    String,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from ...database import Base



class BusinessMember(Base):
    __tablename__ = "business_members"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    business_id = Column(UUID(as_uuid=True), ForeignKey("businesses.id", ondelete="CASCADE"), nullable=False, index=True)
    first_name = Column(String(100), nullable=True)
    last_name = Column(String(100), nullable=True)
    email = Column(String(255), nullable=False,unique=True, index=True)
    phone_number = Column(String(50), nullable=True)
    password = Column(String(255), nullable=False)
    role = Column(String(50), nullable=False, default="sales", index=True)
    city = Column(String(100), nullable=True)
    state = Column(String(100), nullable=True)
    address = Column(String(255), nullable=True)
    country = Column(String(100), nullable=True, index=True)
    status = Column(String(50), nullable=False, default="active", index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    business = relationship(
        "Business",
        back_populates="members",
    )

    vehicles = relationship(
        "BusinessVehicle",
        back_populates="created_by",
    )