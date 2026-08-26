from sqlalchemy import Column, String, DATE, DateTime,ForeignKey, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
import uuid
from datetime import datetime
from ...database import Base

class Users(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    first_name = Column(String(100),nullable=False)
    last_name = Column(String(100),nullable=False)
    email = Column(String(255), nullable=False, unique=True, index=True)
    password = Column(String(255), nullable=False)
    phone_number = Column(String(50), nullable=True)
    gender = Column(String(20), nullable=False)
    image = Column(String(500), nullable=True)
    date_of_birth = Column(DATE,nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    role = Column(String,nullable=False,default="user", index=True)
    # is_verified = Column(String(20),nullable=False,default="not_verified", index=True)

    cart = relationship("CartModel", back_populates="user",uselist=False, cascade="all, delete-orphan")
    addresses =relationship("UserAddress",back_populates="user",uselist=True, cascade="all, delete-orphan")



class OTPModel(Base):
    __tablename__ = "otp"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True,unique=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    otp_code = Column(String(6), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)


class UserAddress(Base):
    __tablename__ = "address"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    
    address_line = Column(String(255), nullable=False)
    location = Column(String(255), index=True, nullable=False)  # e.g., City / State
    country = Column(String(255), nullable=False)
    is_default = Column(Boolean, default=False, nullable=False)  # Renamed from default to avoid keyword overlap

    user = relationship("Users", back_populates="addresses")