from abc import ABC ,abstractmethod
from typing import Optional
from uuid import UUID
from decimal import Decimal
from app.presentation.schemas.orders import CreateOrderSchema

class IOrderRepository(ABC):
    @abstractmethod
    async def create_order(self,data:CreateOrderSchema):
        pass

    @abstractmethod
    async def get_order_by_id(self, order_id: UUID) -> Optional[dict]:
        pass

    # @abstractmethod
    # async def get_orders_by_user_id(self, user_id: UUID) -> list[dict]:
    #     pass

    @abstractmethod
    async def update_order_status(self, order_id: UUID, status: str) -> bool:
        pass

    @abstractmethod
    async def delete_order(self, order_id: UUID) -> bool:
        pass

    @abstractmethod
    async def get_orders(self,customer_id:UUID, page: int = 1, limit: int = 20,status:str| None = None,) -> dict:
        pass

    @abstractmethod
    async def create_order_items(self,order_id: UUID,cart_items: list| None,product=None,quantity: int = 1,colour: str | None = None, ) -> None:
        pass

    # @abstractmethod
    # async def get_by_payment_id(payment_id:UUID):
    #     pass