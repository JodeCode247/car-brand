from sqlalchemy import Column ,Boolean,Numeric, String,ForeignKey,JSON,DateTime
from ...database import Base
from sqlalchemy.dialects.postgresql import UUID
import uuid
from sqlalchemy.orm import relationship
from datetime import datetime


class Wishlist(Base):
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    product_id = Column(UUID, ForeignKey("products.id"), nullable=True,)
    vehicle_id = Column(UUID, ForeignKey("vehicles.id"), nullable=True)
    