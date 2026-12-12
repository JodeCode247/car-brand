import uuid
from datetime import datetime

from sqlalchemy import Column, Numeric, String, ForeignKey, DateTime, Integer
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from decimal import Decimal

from app.presentation.schemas.type import OrderStatus,OrderItemStatus
from ...database import Base


class Orders(Base):
    __tablename__ = "orders"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    order_id = Column(String(100), unique=True, index=True, nullable=False)  # Human-readable order reference
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    payment_id = Column(UUID(as_uuid=True), ForeignKey("payments.id"), nullable=False, unique=True)
    address_id = Column(UUID(as_uuid=True), ForeignKey("address.id", ondelete="RESTRICT"), nullable=False)
    amount = Column(Numeric(12, 2), nullable=False)
    payment_method = Column(String(100), nullable=False)
    shipping_method = Column(String(100), nullable=True)
    delivery_date = Column(DateTime(timezone=True), nullable=True)
    order_date = Column(DateTime(timezone=True), default=datetime.utcnow, index=True, nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    status = Column(String(20), default=OrderStatus.PAYMENT_PENDING, index=True, nullable=False)
    refund_amount = Column(Numeric(12, 2), default=Decimal("0"), nullable=False,server_default="0",)
    source = Column(String(100), nullable=True,default="cart")

    order_items = relationship("OrderItem", back_populates="order", cascade="all, delete-orphan")
    payment = relationship("Payments", back_populates="order", uselist=False)
    shipping_address = relationship("UserAddress")


class OrderItem(Base):
    __tablename__ = "order_items"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    order_id = Column(UUID(as_uuid=True), ForeignKey("orders.id", ondelete="CASCADE"), nullable=False)
    item_name = Column(String(255), nullable=False)
    colour = Column(String(100), nullable=True)
    product_id = Column(UUID(as_uuid=True),ForeignKey("products.id", ondelete="SET NULL"),nullable=True,)
    business_id = Column(UUID(as_uuid=True), ForeignKey("businesses.id", ondelete="RESTRICT"), nullable=True)
    quantity = Column(Integer, default=1, nullable=False)
    unit_price = Column(Numeric(12, 2), nullable=False)
    subtotal = Column(Numeric(12, 2), nullable=False)
    status= Column(String(20), nullable=False, default=OrderItemStatus.PENDING,server_default=OrderItemStatus.PENDING.value,index=True)  # e.g., "pending", "confirmed", "unavailable"


    order = relationship("Orders", back_populates="order_items")
    business = relationship("Business")