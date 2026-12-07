from enum import Enum
from uuid import UUID


class PaymentType(str, Enum):
    CARD = "card"
    TRANSFER = "transfer"
    PAYSTACK = "paystack"


class PaymentStatus(str, Enum):
    PENDING = "pending"
    PAID = "paid"
    FAILED = "failed"
    CANCELLED = "cancelled"
    REFUNDED = "refunded"

class OrderStatus(str, Enum):
    PAYMENT_PENDING = "pending"
    FAILED ="failed"
    CONFIRMED = "confirmed"
    PARTIALLY_CONFIRMED = "partially_confirmed"
    REFUND_REQUIRED="refund_required"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"

class OrderItemStatus(str,Enum):
    PENDING = "pending"          # created, payment not confirmed yet
    CONFIRMED = "confirmed"      # paid and stock taken
    UNAVAILABLE = "unavailable"  # paid, but sold out before confirmation: needs a refund

