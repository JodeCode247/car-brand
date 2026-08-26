from app.domain.interfaces.order_interface import IOrderRepository
from app.core.exceptions.exception import AppException
from app.presentation.schemas.orders import CreateOrderSchema
from app.domain.interfaces.address_interface import IAddressRepository
from app.domain.interfaces.cart_interface import ICartRepository
from  uuid import UUID
from decimal import Decimal
from typing import Optional


class OrderService:
    def __init__(self, repository: IOrderRepository,addressrepo:IAddressRepository,cartrepo:ICartRepository):
        self.repository = repository
        self.addressrepo=addressrepo
        self.cartrepo = cartrepo
        self.session = self.repository.session

    async def create_order(self, user_id: UUID, data: CreateOrderSchema) -> Optional[UUID]:
        cart = await self.cartrepo.findCartByUserId(user_id=user_id)
        #  Calculate prices from trusted DB data
        
        cart_items = await self.cartrepo.getCartWithItems(cart.id)
        if cart_items is None:
            raise AppException(
                status_code=400,
                error_code="CART_EMPTY",
                message="Cart is empty",
            )
        cart_subtotal = Decimal("0")
        for item in cart_items:
            total = item.subtotal
            cart_subtotal+=total   
            return cart_subtotal
        
        if data.address is not None:
            address_id = await self.addressrepo.create_address(
                user_id=user_id,
                data=data.address,
            )
        address_id = data.address_id
        if address_id is None:
            raise AppException(status_code=400, error_code="ADDRESS_REQUIRED", message="Address is required to create an order")
        
        return await self.repository.create_order(
            data=data,
            user_id=user_id,
            address_id=address_id,
            payment_type=data.payment_type,
            delivery_date=data.delivery_date,
            amount=cart_subtotal,
        )








    async def get_order_by_id(self, order_id: UUID,user_id: UUID | None=None) -> Optional[CreateOrderSchema]:
        order = await self.repository.get_order_by_id(order_id=order_id, user_id=user_id)
        if order is None:
            raise AppException(status_code=404, error_code="ORDER_NOT_FOUND", message=f"Order with id {order_id} not found") 
        return order
    
    async def get_my_orders(self, customer_id: UUID, page: int = 1, limit: int = 20, status: str | None = None, payment_status: str | None = None, search: str | None = None) -> dict:
        return await self.repository.get_orders(customer_id=customer_id, page=page, limit=limit, status=status, payment_status=payment_status, search=search)
    
    async def get_all_orders(self, page: int = 1, limit: int = 20,status:str| None = None, payment_status: str | None = None, search: str | None = None) -> dict:
        return await self.repository.get_orders(page=page, limit=limit, status=status, payment_status=payment_status, search=search)
    
    async def update_order_status(self, order_id: UUID, new_status: str) -> bool:
        if new_status not in ["processing", "shipped", "delivered", "cancelled"]:
            raise AppException(status_code=400, error_code="INVALID_STATUS", message=f"Invalid status: {new_status}")
        
        order = await self.repository.get_order_by_id(order_id)
        if order is None:
            raise AppException(
                    status_code=404,
                    error_code="ORDER_NOT_FOUND",
                    message=f"Order with id {order_id} not found"
                )
        await self.repository.update_order_status(order_id=order_id, status=new_status)
        await self.session.commit()
        return True
    
    async def delete_order(self, order_id: UUID) -> bool:
        order = await self.repository.get_order_by_id(order_id=order_id)
        if order:
            return await self.repository.delete_order(order_id=order_id)
        return False
    