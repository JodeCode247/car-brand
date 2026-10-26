from typing import Optional
from uuid import UUID

from sqlalchemy import delete, select, update,or_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.infrastructure.models import CartItem, CartModel
from app.domain.interfaces.cart_interface import ICartRepository


class CartRepository(ICartRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create_cart(self) -> CartModel:
        cart = CartModel()
        self.session.add(cart)
        await self.session.flush()
        return cart

    async def findById(self,cart_id: UUID |None=None) -> Optional[CartModel]:
        if cart_id is None:
            return None
        result = await self.session.execute(
            select(CartModel).where(CartModel.id == cart_id)
            .options(selectinload(CartModel.cart_items))
        )
        return result.scalar_one_or_none()


    async def findCartByUserId(self,user_id: UUID) -> Optional[CartModel]:
        stmt = (
            select(CartModel)
            .where(CartModel.user_id == user_id)
            .options(
                selectinload(CartModel.cart_items)
                .selectinload(CartItem.product),
                selectinload(CartModel.cart_items)
                .selectinload(CartItem.business_vehicle),
            )
        )

        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
    
    async def findExistingCartItemByProductId(
                self,
                cart_id: UUID,
                product_id: UUID | None,
                vehicle_id: UUID | None,
            ) -> Optional[CartItem]:

        stmt = select(CartItem).where(CartItem.cart_id == cart_id)

        if product_id is not None:
            stmt = stmt.where(CartItem.product_id == product_id)
        elif vehicle_id is not None:
            stmt = stmt.where(CartItem.vehicle_id == vehicle_id)

        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
    
        
    

    async def addToCart(self,cart_id: UUID,
        quantity: int,
        product_id: UUID | None = None,
        vehicle_id: UUID | None = None,
        color: str | None = None
        ) -> CartItem:

        existing_cart_item = await self.findExistingCartItemByProductId(cart_id=cart_id,product_id=product_id,vehicle_id=vehicle_id)
        if existing_cart_item:
            existing_cart_item.quantity += quantity
            return existing_cart_item
        
        new_cart_item = CartItem(
            cart_id=cart_id,
            quantity=quantity,
            item_type= "product" if product_id else "vehicle",
            product_id=product_id,
            vehicle_id=vehicle_id,
            colour=color)
        self.session.add(new_cart_item)

        await self.session.flush()
        return new_cart_item


    async def getCartWithItems(self,cart_id: UUID,) -> Optional[CartModel]:
        result = await self.session.execute(
            select(CartModel)
            .where(CartModel.id == cart_id)
            .options(
                selectinload(CartModel.cart_items)
                .selectinload(CartItem.product),

                selectinload(CartModel.cart_items)
                .selectinload(CartItem.business_vehicle),
        )
            )

        return result.unique().scalar_one_or_none()

    async def getExistingCartItem(
        self,
        cart_id: UUID,
        cart_item_id: UUID | None = None,
    ) -> Optional[CartItem]:

        stmt = select(CartItem).where(
            CartItem.cart_id == cart_id
        )

        if cart_item_id:
            stmt = stmt.where(CartItem.id == cart_item_id)
        result = await self.session.execute(stmt)

        return result.scalar_one_or_none()

    async def delete_cart_item(self, cart_item_id: UUID) ->  bool:
        result = await self.session.execute(
            delete(CartItem).where(CartItem.id == cart_item_id)
        )
        return result.rowcount > 0


    async def clear_cart_items(self,cart_id: UUID,) -> bool:
        result = await self.session.execute(
            delete(CartItem).where(CartItem.cart_id == cart_id)
        )
        return result.rowcount > 0
    
    async def delete_cart(self, cart_id: UUID):
        result = await self.session.execute(delete(CartModel).where(CartModel.id == cart_id))
        return result.rowcount > 0
