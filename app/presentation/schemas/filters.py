from pydantic import BaseModel, Field,model_validator
from typing import Optional
from uuid import UUID


class VehicleFilterParams(BaseModel):
    make:Optional[str] = None
    engine:Optional[str] = None
    fuel_type:Optional[str] = None
    max_price:Optional[str] = None
    colors:Optional[str] = Field(None,description="Search for specific color inside the array")
    features:Optional[str] = Field(None,description="Search for specific color inside the array")
    location:Optional[str] = None
    year:Optional[str] = None
    model:Optional[str] = None



class CartItemAddRequest(BaseModel):
    quantity: int = Field(..., gt=0, description="Quantity must be greater than 0")
    product_id: Optional[UUID] = None
    vehicle_id: Optional[UUID] = None
    color:Optional[str] = None

    @model_validator(mode="after")
    def validate_single_item_type(self):
        """Ensures that one, and only one, asset type is target payload structured."""
        if not self.product_id and not self.vehicle_id:
            raise ValueError("Must provide either a product_id or a vehicle_id.")
        if self.product_id and self.vehicle_id:
            raise ValueError("Cannot add a product and a vehicle inside the same individual item line.")
        return self