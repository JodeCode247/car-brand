from sqlalchemy import Column , Integer, String ,ForeignKey,DateTime
from ...database import Base
from sqlalchemy.dialects.postgresql import UUID
import uuid
from sqlalchemy.orm import relationship
from decimal import Decimal
from datetime import datetime




class CartModel(Base):
    __tablename__ = "cart"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id",ondelete="CASCADE"),nullable=True,unique=True)
    session_id = Column(String(255), nullable=True)
  
    cart_items = relationship("CartItem", back_populates="cart", cascade="all, delete-orphan",order_by="CartItem.created_at.asc()")
    user = relationship("Users", back_populates='cart')

    def __repr__(self):
        return f"<Cart(id={self.id})>"

class CartItem(Base):
    __tablename__ = "cart_items"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    cart_id = Column(UUID(as_uuid=True), ForeignKey("cart.id",ondelete="CASCADE"), nullable=False)
    item_type = Column(String(50), nullable=False)  # "product" or "vehicle"
    product_id = Column(UUID, ForeignKey("products.id",ondelete="CASCADE"), nullable=True,)
    vehicle_id = Column(UUID, ForeignKey("business_vehicles.id",ondelete="CASCADE"), nullable=True)
    colour = Column(String(100), nullable=True)
    quantity = Column(Integer, nullable=False,default=1)
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow, index=True, nullable=False)

    cart = relationship("CartModel", back_populates="cart_items")
    product = relationship("ProductModels", back_populates="cart_items")
    business_vehicle  = relationship("BusinessVehicle", back_populates="cart_items")

    def __repr__(self):
        return f"<CartITEM(id={self.id}, {self.item_type})>"
    
    @property
    def subtotal(self) -> Decimal:
        if self.item_type == "product" and self.product_id:
            return self.quantity * self.product.price
        elif self.item_type == "vehicle" and self.vehicle_id:
            return self.quantity * self.vehicle.price
        return Decimal(0)
