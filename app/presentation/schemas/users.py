from pydantic import (BaseModel,EmailStr,ConfigDict,Field,field_validator)
from typing import Optional
from uuid import UUID
from datetime import date, datetime

class UserBase(BaseModel):
    first_name: str = Field(..., max_length=100)
    last_name: str = Field(..., max_length=100)
    email: EmailStr
    phone_number: Optional[str] = Field(None, max_length=50)
    gender: Optional[str] = Field(None, max_length=20)
    image: Optional[str] = Field(None, max_length=500)
    date_of_birth: Optional[date] = None

    @field_validator("first_name", "last_name", "gender")
    @classmethod
    def clean_text(cls, value: str) -> str:
        return value.strip()

    @field_validator("first_name", "last_name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        if not value.replace(" ", "").isalpha():
            raise ValueError("Name can only contain letters")

        return value.title()

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: EmailStr) -> str:
        return str(value).strip().lower()



class UserAddressCreate(BaseModel):
    address_line: str = Field(..., max_length=255)
    location: str = Field(..., max_length=255)
    country: str = Field(..., max_length=255)

    @field_validator("location", "country", "address_line")
    @classmethod
    def normalize_text(cls, value: str) -> str:
        return str(value).strip().title()
    
class UserCreate(UserBase):
    password: str = Field(..., min_length=8, max_length=100)
    address: Optional[UserAddressCreate] = None

    @field_validator("password")
    @classmethod
    def validate_password(cls, value: str) -> str:
        if not any(char.isupper() for char in value):
            raise ValueError(
                "Password must contain at least one uppercase letter"
            )

        if not any(char.islower() for char in value):
            raise ValueError(
                "Password must contain at least one lowercase letter"
            )

        # if not any(char.isdigit() for char in value):
        #     raise ValueError(
        #         "Password must contain at least one digit"
        #     )

        # if not any(not char.isalnum() for char in value):
        #     raise ValueError(
        #         "Password must contain at least one special character"
        #     )

        return value

class UserLogin(BaseModel):
    email:EmailStr
    password: str = Field(..., min_length=8, max_length=100)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: EmailStr) -> str:
        return str(value).strip().lower()



class UserResponse(BaseModel):
    id: UUID
    first_name: str
    last_name: str
    email: EmailStr
    phone_number: str | None = None
    gender: str | None = None
    image: str | None = None
    account_type: str = "user"

    model_config = ConfigDict(from_attributes=True)