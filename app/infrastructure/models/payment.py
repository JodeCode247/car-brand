from sqlalchemy import (
    Column,
    DateTime,
    Enum,
    Numeric,
    String,
    ForeignKey,
)
from ...database import Base
from sqlalchemy.dialects.postgresql import UUID
import uuid
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.presentation.schemas.type import PaymentStatus


class Payments(Base):
    __tablename__ = "payments"
    __mapper_args__ = {"eager_defaults": True}

    id = Column(UUID(as_uuid=True),primary_key=True,default=uuid.uuid4,)
    user_id = Column(UUID(as_uuid=True),ForeignKey("users.id"),nullable=False,index=True,)
    reference = Column(String(100),nullable=False,unique=True,index=True,)
    email = Column(String(255), nullable=False, index=True)
    provider_transaction_id = Column(String(150),nullable=True,unique=True,)
    amount = Column(Numeric(12, 2),nullable=False,)
    currency = Column(String(10),nullable=False,default="NGN",)
    status = Column(Enum(PaymentStatus),nullable=False,default=PaymentStatus.PENDING,)
    provider = Column(String(50),nullable=False,)
    delivery_date = Column(DateTime(timezone=True), nullable=True)
    payment_type = Column(String(50),nullable=True,)
    error_message = Column(String(100), nullable=True)      
    shipping_method = Column(String(100), nullable=True)  # e.g., "standard", "express"  
    created_at = Column(DateTime(timezone=True),server_default=func.now(),)
    updated_at = Column(DateTime(timezone=True),server_default=func.now(),onupdate=func.now(),)

    order = relationship("Orders",back_populates="payment",uselist=False, cascade="all, delete-orphan",)