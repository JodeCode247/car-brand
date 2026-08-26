from uuid import UUID
from datetime import datetime
from  fastapi import Form
from decimal import Decimal
from typing import List, Optional
from pydantic import BaseModel, Field ,ConfigDict,AliasChoices

class ProductCreate(BaseModel):
    title: str = Field(..., max_length=255)
    slug: Optional[str] = Field(None, max_length=255)
    description: Optional[str] = None
    price: Decimal
    old_price: Optional[Decimal] = None
    category: str = Field(..., max_length=100)
    quantity: int = 0
    images: List[str] = Field(default_factory=list)

    @classmethod
    def as_form(
        cls,
        title: str = Form(..., max_length=255),
        description: Optional[str] = Form(None),
        price: Decimal = Form(...),
        old_price: Optional[Decimal] = Form(None),
        category: str = Form(..., max_length=100),
        quantity: int = Form(0),
    ):
        return cls(
            title=title,
            description=description,
            price=price,
            old_price=old_price,
            category=category,
            quantity=quantity,
        )



class ProductResponse(ProductCreate):
    id: UUID
    in_stock: bool
    images: List[str]
    rating: float
    created_at: datetime
    reviews: int = Field(
        validation_alias=AliasChoices("reviews", "reviews_count")
    )

    model_config = ConfigDict(from_attributes=True)
    
# VEHICLES
class VehicleCreate(BaseModel):
    make: str = Field(..., max_length=100)
    model: str = Field(..., max_length=100)
    slug: Optional[str] = Field(None, max_length=255)
    year: int
    price: Decimal
    old_price: Optional[Decimal] = None
    engine: str = Field(..., max_length=100)
    transmission: str = Field(..., max_length=50)
    fuel_type: str = Field(..., max_length=50)
    mileage: int
    condition: str = Field(..., max_length=50)
    colors: List[str] = Field(default_factory=list)
    features: List[str] = Field(default_factory=list)
    images: List[str] = Field(default_factory=list)
    description: Optional[str] = None
    location: str = Field(..., max_length=255)
    in_stock: bool = True
    free_shipping: bool = False

    @classmethod
    def as_form( 
        cls,
        make: str = Form(..., max_length=100),
        model: str = Form(..., max_length=100),
        year: int = Form(...),
        price: Decimal = Form(...),
        old_price: Optional[Decimal] = Form(None),
        engine: str = Form(..., max_length=100),
        transmission: str = Form(..., max_length=50),
        fuel_type: str = Form(..., max_length=50),
        mileage: int = Form(...),
        condition: str = Form(..., max_length=50),
        colors: str = Form(""),
        features: str = Form(""),
        description: Optional[str] = Form(None),
        location: str = Form(..., max_length=255),
        in_stock: bool = Form(True),
        free_shipping: bool = Form(False),
    ):
        return cls(
            make=make,
            model=model,
            year=year,
            price=price,
            old_price=old_price,
            engine=engine,
            transmission=transmission,
            fuel_type=fuel_type,
            mileage=mileage,
            condition=condition,
            colors=[
            color.strip()
            for color in colors.split(",")
            if color.strip()
        ],
            features=[
                feature.strip()
                for feature in features.split(",")
                if feature.strip()
            ],
            description=description,
            location=location,
            in_stock=in_stock,
            free_shipping=free_shipping
        )   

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

class CartItemResponse(BaseModel):
    id: UUID
    product_id: Optional[UUID] = None
    vehicle_id: Optional[UUID] = None
    quantity: int
    
    model_config = ConfigDict(from_attributes=True)
