from typing import Optional
from uuid import UUID
from decimal import Decimal
from sqlalchemy import delete, select, update, or_, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from app.infrastructure.models import Orders, OrderItem, UserAddress
from app.domain.interfaces.order_interface import IOrderRepository
from app.presentation.schemas.orders import CreateOrderSchema


class OrderRepository(IOrderRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create_order(self,data:CreateOrderSchema,user_id: UUID,address_id: UUID,payment_id: UUID,amount:Decimal) -> Optional[UUID]:
        new_order = Orders(user_id=user_id,
                           address_id=address_id,
                           payment_id=payment_id,
                           amount=amount,
                           payment_type=data.payment_type,
                           delivery_date=data.delivery_date,
                           shipping_method=data.shipping_method
                           )
        self.session.add(new_order)
        await self.session.flush()
        return new_order.id
    
    async def get_order_by_id(self, order_id: UUID,user_id: UUID | None = None,) -> Optional[dict]:
        conditions = [
        Orders.id == order_id
        ]
        if user_id is not None:
            conditions.append(Orders.user_id == user_id)

        query = (select(Orders)
        .where(*conditions)
        .options(selectinload(Orders.order_items)))

        result = await self.session.execute(query)
        return result.scalar_one_or_none()
    
    async def get_order_by_payment_id(self,payment_id:UUID):
        result = await self.session.execute(
            select(Orders).where(Orders.payment_id == payment_id)
        )
        order = result.scalar_one_or_none()
        return order



    async def update_order_status(self, order_id: UUID, status: str) -> bool:
        stmt = update(Orders).where(Orders.id == order_id).values(status=status)
        result = await self.session.execute(stmt)
        await self.session.flush()
        return result.rowcount > 0


    async def delete_order(self, order_id: UUID) -> bool:
        stmt = delete(Orders).where(Orders.id == order_id)
        result = await self.session.execute(stmt)
        await self.session.flush()
        return result.rowcount > 0
        

    async def get_orders(
            self,
            customer_id: UUID | None = None,
            page: int = 1,
            limit: int = 20,
            status: str | None = None,
            payment_status: str | None = None,
            search: str | None = None,
        ):
        offset = (page - 1) * limit

        conditions = []

        if customer_id is not None:
            conditions.append(
                Orders.user_id == customer_id
            )

        if status is not None:
            conditions.append(
                Orders.status == status
            )

        if payment_status is not None:
            conditions.append(
                Orders.payment_status == payment_status
            )

        if search:
            conditions.append(
                Orders.order_number.ilike(f"%{search}%")
            )

        stmt = (
            select(Orders)
            .where(*conditions)
            .order_by(Orders.created_at.desc())
            .offset(offset)
            .limit(limit)
        )

        result = await self.session.execute(stmt)

        return result.scalars().all()
    

    async def create_order_items(
        self,
        *,
        order_id: UUID,
        cart_items: list,
    ) -> None:

        for item in cart_items:

            if item.item_type == "product":
                unit_price = item.product.price
                item_name = item.product.name

            else:
                unit_price = item.vehicle.price
                item_name = item.vehicle.name

            subtotal = unit_price * item.quantity

            order_item = OrderItem(
                order_id=order_id,
                product_id=item.product_id,
                vehicle_id=item.vehicle_id,
                quantity=item.quantity,
                unit_price=unit_price,
                subtotal=subtotal,
                item_type=item.item_type,
                item_name=item_name,
                colour = item.colour
            )

            self.session.add(order_item)

        await self.session.flush()