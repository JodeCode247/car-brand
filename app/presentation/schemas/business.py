from datetime import datetime
from decimal import Decimal
from typing import Optional
from uuid import UUID
import re

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator,computed_field


class BusinessRegister(BaseModel):
    business_name: str = Field(..., min_length=2, max_length=150)
    email: EmailStr
    first_name :str = Field(..., min_length=2, max_length=50)
    last_name : str = Field(..., min_length=2, max_length=50)
    slug:Optional[str] = None 
    password: str = Field(..., min_length=8, max_length=100)
    phone_number: str = Field(..., min_length=5, max_length=50)
    description: Optional[str] = Field(None, max_length=2000)
    address: Optional[str] = Field(None, max_length=255)
    city: Optional[str] = Field(None, max_length=100)
    country: Optional[str] = Field(None, max_length=100)

    @field_validator("business_name",mode="before",)
    @classmethod
    def normalize_text(cls, value):
        if not isinstance(value, str):
            raise ValueError("Must be a valid string.")

        value = " ".join(value.strip().split()).title()  # Normalize whitespace and capitalize
        

        if not value:
            raise ValueError("Field cannot be empty.")

        return value

    @field_validator("business_name")
    @classmethod
    def validate_business_name(cls, value: str) -> str:
        if not re.match(r"^[a-zA-Z0-9&'.,()\- ]+$", value):
            raise ValueError(
                "Business name contains invalid characters."
            )

        return value

    @field_validator("email", mode="before")
    @classmethod
    def normalize_email(cls, value):
        if isinstance(value, str):
            return value.strip().lower()

        return value

    @field_validator("phone_number", mode="before")
    @classmethod
    def validate_phone_number(cls, value):
        if not isinstance(value, str):
            raise ValueError("Phone number must be a string.")

        value = value.strip()

        if not re.match(r"^\+?[0-9\s\-()]+$", value):
            raise ValueError("Invalid phone number format.")

        digits = re.sub(r"\D", "", value)

        if len(digits) < 7 or len(digits) > 15:
            raise ValueError("Phone number must contain between 7 and 15 digits.")

        return value

    @field_validator("password")
    @classmethod
    def validate_password(cls, value: str) -> str:
        if not re.search(r"[A-Z]", value):
            raise ValueError(
                "Password must contain at least one uppercase letter."
            )

        # if not re.search(r"[a-z]", value):
        #     raise ValueError(
        #         "Password must contain at least one lowercase letter."
        #     )

        # if not re.search(r"\d", value):
        #     raise ValueError(
        #         "Password must contain at least one digit."
        #     )

        # if not re.search(r"[^A-Za-z0-9]", value):
        #     raise ValueError(
        #         "Password must contain at least one special character."
        #     )
        if len(value) < 8 or len(value) > 100:
            raise ValueError(
                "Password must be at least 8 characters long."
            )
        return value


class BusinessLogin(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=100)


class BusinessResponse(BaseModel):
    id: UUID
    name: str
    first_name: str
    last_name: str
    email: EmailStr
    slug: str
    phone_number: str
    description: str | None = None
    logo: str | None = None
    address: str | None = None
    location: str | None = None
    country: str | None = None
    status: str
    role: str
    created_at: datetime
    account_type: str = "business"

    model_config = ConfigDict(from_attributes=True)

class BusinessMemberCreate(BaseModel):
    first_name: Optional[str] = Field(default=None, min_length=2, max_length=100)
    last_name: Optional[str] = Field(default=None, min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=100)
    phone_number: Optional[str] = Field(default=None, max_length=50)
    
    @field_validator("first_name","last_name",mode="before")
    @classmethod
    def normalize_text(cls, value):
        if not isinstance(value, str):
            raise ValueError("Must be a valid string.")

        value = " ".join(value.strip().split()).title()  # Normalize whitespace and capitalize
        
        if not value:
            raise ValueError("Field cannot be empty.")

        return value
    
    @field_validator("email", mode="before")
    @classmethod
    def normalize_email(cls, value):
        if isinstance(value, str):
            return value.strip().lower()

        return ValueError("Field cannot be empty.")

class BusinessMemberResponse(BaseModel):
    id: UUID
    business_id: UUID
    first_name: str | None
    last_name: str | None
    email: EmailStr
    phone_number: Optional[str]
    role: str
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)



class BusinessVehicleCreate(BaseModel):
    make: str = Field(..., max_length=100)
    model: str = Field(..., max_length=100)
    slug: Optional[str] = None
    year: int = Field(..., ge=1900, le=2100)
    price: Decimal = Field(..., gt=0)
    condition: str = Field(..., max_length=50)
    mileage: Optional[int] = Field(None, ge=0)
    # transmission: Optional[str] = Field(None, max_length=50)
    color: Optional[str] = Field(None, max_length=50)
    vin: Optional[str] = Field(None, max_length=100)
    discount: Optional[Decimal] = Field(None, ge=0, le=100)
    description:Optional[str] = Field(None, max_length=500)

    @field_validator("make","model","color",mode="before")
    @classmethod
    def normalize_text(cls, value):
        if not isinstance(value, str):
            raise ValueError("Must be a valid string.")

        value = " ".join(value.strip().split()).title()  # Normalize whitespace and capitalize
        
        if not value:
            raise ValueError("Field cannot be empty.")

        return value
    
    @field_validator("vin", mode="before")
    @classmethod
    def normalize_vin(cls, vin):
        if vin is None:
            return None

        if not isinstance(vin, str):
            raise ValueError("Must be a valid string.")

        vin = " ".join(vin.strip().split()).upper()

        return vin or None



class VehicleImageResponse(BaseModel):
    id: UUID
    image_url: str
    is_primary: bool
    sort_order: int

    model_config = ConfigDict(from_attributes=True)
    
class BusinessSummary(BaseModel):
    id: UUID
    name: str
    logo: str | None

    model_config = ConfigDict(from_attributes=True)



class BusinessVehicleResponse(BaseModel):
    id: UUID
    business_id: UUID
    model: str
    year: int | None
    make: str
    price: Decimal
    mileage: int | None
    color: str | None
    condition: str
    description: str | None
    status: str
    images: list[VehicleImageResponse] = []

    model_config = ConfigDict(from_attributes=True)