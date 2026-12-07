from abc import ABC ,abstractmethod
from app.presentation.schemas.base import ProductResponse
from typing import Optional
from uuid import UUID
from app.infrastructure.models import CartModel, CartItem


class ICartRepository(ABC):
    @abstractmethod
    async def create_cart(self):
        pass

    @abstractmethod
    async def findById(self,id:UUID):
        pass

    @abstractmethod
    async def findCartByUserId(self,user_id:UUID):
        pass

    @abstractmethod
    async def addToCart(self, cart_id: UUID, quantity: int,product_id: Optional[UUID] = None, vehicle_id: Optional[UUID] = None, color: Optional[str] = None) -> Optional[CartItem]:
        pass


    @abstractmethod
    async def getCartWithItems(self,cart_id:UUID):
        pass

    @abstractmethod 
    async def getExistingCartItem(self,product_id:UUID | None = None, vehicle_id:UUID | None = None, cart_id:UUID = None, item_id:UUID | None = None) -> Optional[CartItem]:
        pass

    @abstractmethod
    async def delete_cart_item(self, cart_item_id: UUID):
        pass

    @abstractmethod
    async def clear_cart_items(self, cart_id: UUID):
        pass

    @abstractmethod
    async def delete_cart(self,cart_id:UUID):
        pass

    @abstractmethod
    async def findExistingCartItemByProductId(self, cart_id: UUID, product_id: Optional[UUID] = None, vehicle_id: Optional[UUID] = None) -> Optional[CartItem]:
        pass





