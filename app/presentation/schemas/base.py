from uuid import UUID
from datetime import datetime
from  fastapi import Form
from decimal import Decimal
from typing import List, Optional
from pydantic import BaseModel, Field ,ConfigDict,AliasChoices,field_validator

class ProductCreate(BaseModel):
    title: str = Field(..., max_length=255)
    slug: Optional[str] = Field(None, max_length=255)
    description: Optional[str] = None
    price: Decimal
    category: str = Field(..., max_length=100)
    quantity: int = 0
    images:List[str]



class ProductResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    title: str
    slug: str
    description: Optional[str] = None
    price: Decimal
    old_price: Optional[Decimal] = None
    quantity: int
    in_stock: bool
    images: List[str] = Field(default_factory=list)
    rating: float
    reviews: int = Field(validation_alias=AliasChoices("reviews", "reviews_count"))
    category_id: UUID
    created_at: datetime

    
# VEHICLES
class VehicleCreate(BaseModel):
    make: str = Field(..., max_length=100)
    model: str = Field(..., max_length=100)
    category: str = Field(..., max_length=100)
    slug: Optional[str] = Field(None, max_length=255)
    # year: int
    doors: int
    seats: int
    engine: str = Field(..., max_length=100)
    transmission: str = Field(..., max_length=50)
    fuel_type: str = Field(..., max_length=50)
    description: Optional[str] = None

    # @field_validator("year")
    # @classmethod
    # def validate_year(cls, value):
    #     current_year = datetime.now().year
    #     if value < 1886 or value > current_year:
    #         raise ValueError(f"Year must be between 1886 and {current_year}")
    #     return value
    
    @field_validator("fuel_type")
    @classmethod
    def validate_fuel_type(cls, value):
        valid_fuel_types = ["Petrol", "Diesel", "Electric", "Hybrid"]
        if value not in valid_fuel_types:
            raise ValueError(f"Invalid fuel type. Must be one of {valid_fuel_types}")
        return value

    @field_validator("make", "model", "category", "engine", "transmission", "fuel_type", mode="before")
    @classmethod
    def normalize_text(cls, value):
        if not isinstance(value, str):
            raise ValueError("Must be a valid string.")

        value = " ".join(value.strip().split()).title()  # Normalize whitespace and capitalize
        

        if not value:
            raise ValueError("Field cannot be empty.")

        return value


class VehicleResponse(VehicleCreate):
    id: UUID
    make: str
    slug: str
    model: str
    year: int
    price: float
    engine: str
    transmission: str
    fuel_type: str
    mileage: int
    condition: str
    colors: List[str]
    images: List[str]
    features: List[str]
    description: Optional[str] = None
    location: str
    in_stock: bool
    
    model_config = ConfigDict(from_attributes=True)

# CART

class CartItemDisplay(BaseModel):
    id: UUID
    item_id: UUID
    item_type: str
    name: str
    image: str | None = None
    price: Decimal
    quantity: int
    colour: str | None = None
    subtotal: Decimal


class CartResponse(BaseModel):
    id:UUID
    items: list[CartItemDisplay]
    total: Decimal




class CategoryCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    slug: Optional[str] = Field(None, max_length=100)  # made from the name if left out

    @field_validator("name")
    @classmethod
    def clean_name(cls, value: str) -> str:
        value = " ".join(value.split())  # trims and collapses extra spaces
        if len(value) < 2:
            raise ValueError("Name must be at least 2 characters")
        return value


class CategoryResponse(BaseModel):
    id: UUID
    name: str
    slug: str

    model_config = ConfigDict(from_attributes=True)