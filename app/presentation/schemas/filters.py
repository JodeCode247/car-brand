from pydantic import BaseModel, Field,model_validator
from typing import Optional
from uuid import UUID


class VehicleSearchParams(BaseModel):
    query: Optional[str] = Field(None, min_length=1, max_length=100)
    category: Optional[str] = Field(None, max_length=100)
    make: Optional[str] = Field(None, max_length=100)
    year: Optional[int] = Field(None, ge=1900, le=2100)
    model: Optional[str] = Field(None, max_length=100)

    min_mileage: Optional[int] = Field(None, ge=0)
    max_mileage: Optional[int] = Field(None, ge=0)

    min_price: Optional[float] = Field(None, ge=0)
    max_price: Optional[float] = Field(None, ge=0)

    fuel_type: Optional[str] = Field(None, max_length=50)
    transmission: Optional[str] = Field(None, max_length=50)
    body_type: Optional[str] = Field(None, max_length=50)

    page: int = Field(1, ge=1)
    limit: int = Field(20, ge=1, le=100)



class CartItemAddRequest(BaseModel):
    quantity: int = Field(..., gt=0, description="Quantity must be greater than 0")
    product_id: Optional[UUID] = None
    vehicle_id: Optional[UUID] = None
    colour:Optional[str] = None

    @model_validator(mode="after")
    def validate_single_item_type(self):
        """Ensures that one, and only one, asset type is target payload structured."""
        if not self.product_id and not self.vehicle_id:
            raise ValueError("Must provide either a product_id or a vehicle_id.")
        if self.product_id and self.vehicle_id:
            raise ValueError("Cannot add a product and a vehicle inside the same individual item line.")
        return self