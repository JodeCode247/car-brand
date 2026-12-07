from pydantic import BaseModel,Field,model_validator
from uuid import UUID
from decimal import Decimal
from datetime import datetime
from typing import Optional,List,Literal
from app.presentation.schemas.type import OrderStatus


#ADDRESS RESPONSE SCHEMA
class AddressBase(BaseModel):
    address_line: str = Field(..., max_length=255)
    location: str = Field(..., max_length=255)
    country: str = Field(..., max_length=255)
    is_default: bool = False

class AddressCreate(AddressBase):
    pass

class AddressResponse(AddressBase):
    id: UUID
    user_id: UUID

    class Config:
        from_attributes = True

class OrderItemSchema(BaseModel):
    order_id : UUID
    item_name : str
    colour : str

class CreateOrderSchema(BaseModel):
    address_id :Optional[UUID] = None
    payment_id :Optional[UUID] = None
    payment_type:str
    amount:float
    delivery_date:datetime
    address: Optional[AddressCreate] = None
    shipping_method: Optional[str] = None  # e.g., "standard", "express"


class BuyNowSchema(BaseModel):
    item_type: Literal["product", "vehicle"] = "product"
    item_id: UUID
    quantity: int = Field(ge=1, le=99)
    colour: Optional[str] = None
    payment_method: Literal["card", "transfer", "ussd"]
    address_id: Optional[UUID] = None
    address: Optional[AddressCreate] = None  # needs an is_default field, the drawer sends it
    delivery_date: Optional[datetime] = None
    shipping_method: Optional[str] = None

    @model_validator(mode="after")
    def validate_quantity(self):
        if self.item_type == "vehicle" and self.quantity != 1:
            raise ValueError("Vehicle quantity must be 1.")

        return self
    
    @model_validator(mode="after")
    def need_an_address(self):
        if self.address is None and self.address_id is None:
            raise ValueError("Address is required")
        return self
#ORDER RESPONSE

class OrderItemResponse(BaseModel):
    id: UUID
    product_id: Optional[UUID] = None
    vehicle_id: Optional[UUID] = None
    quantity: int
    price_at_purchase: Decimal

    class Config:
        from_attributes = True

class OrderResponse(BaseModel):
    id: UUID
    order_id: str
    user_id: Optional[UUID]
    address_id: UUID
    amount: Decimal
    payment_status: str
    payment_method: str
    shipping_method: str
    status: OrderStatus
    order_date: datetime
    delivery_date: Optional[datetime] = None
    
    # Nested lists read cleanly through SQLAlchemy relations
    order_items: List[OrderItemResponse] = Field(default_factory=list)
    shipping_address: Optional[AddressResponse] = None

    class Config:
        from_attributes = True



class UpdateOrderStatusRequest(BaseModel):
    status: OrderStatus
