from enum import Enum
from uuid import UUID


class PaymentType(str, Enum):
    CARD = "card"
    TRANSFER = "transfer"
    PAYSTACK = "paystack"

class PaymentProvider(str, Enum):
    PAYSTACK = "paystack"
    STRIPE = "stripe"

class PaymentStatus(str, Enum):
    PENDING = "pending"
    PAID = "paid"
    FAILED = "failed"
    CANCELLED = "cancelled"
    REFUNDED = "refunded"


class OrderStatus(str, Enum):
    PAYMENT_PENDING = "pending"
    FAILED="failed"
    CONFIRMED = "confirmed"
    PROCESSING = "processing"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"


