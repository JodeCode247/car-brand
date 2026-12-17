from typing import Optional
from uuid import UUID
from datetime import datetime, date, time, timedelta, timezone
from decimal import Decimal
from sqlalchemy import delete, select, update, or_, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from app.infrastructure.models import Orders, OrderItem, UserAddress
from app.domain.interfaces.order_interface import IOrderRepository
from app.presentation.schemas.orders import CreateOrderSchema


NIGERIA = timezone(timedelta(hours=1))   # Nigeria has no daylight saving

def _day_start_utc(day: date) -> datetime:
        """Midnight at the start of `day` in Nigeria, as a naive UTC time (matches a utcnow() column)."""
        return datetime.combine(day, time.min, tzinfo=NIGERIA).astimezone(timezone.utc).replace(tzinfo=None)


class OrderRepository(IOrderRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create_order(self,
            *,
            user_id: UUID,
            address_id: UUID,
            payment_id: UUID,
            amount: Decimal,
            order_id: str,
            payment_method: str,
            delivery_date: datetime,
            shipping_method: str | None = None,
            source: str = "cart",
        ) -> Orders:
        new_order = Orders(user_id=user_id,
                           address_id=address_id,
                           payment_id=payment_id,
                           amount=amount,
                           order_id=order_id,
                           payment_method=payment_method,
                           delivery_date=delivery_date,
                           shipping_method=shipping_method,
                           source=source
                           )
        self.session.add(new_order)
        await self.session.flush()
        return new_order
    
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
            select(Orders)
            .options(selectinload(Orders.order_items))       # load the items now, in the same step
            .where(Orders.payment_id == payment_id)
        )
        return result.scalar_one_or_none()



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


    

    async def get_orders(self, *, customer_id, page, limit, status=None, date_from=None, date_to=None):
        conditions = [Orders.user_id == customer_id]
        if status:
            conditions.append(Orders.status == status)
        if date_from:
            conditions.append(Orders.order_date >= _day_start_utc(date_from))
        if date_to:
            # up to the end of that day, not the start of it
            conditions.append(Orders.order_date < _day_start_utc(date_to + timedelta(days=1)))

        total = await self.session.scalar(select(func.count()).select_from(Orders).where(*conditions))

        result = await self.session.execute(
            select(Orders)
            .options(selectinload(Orders.order_items))
            .where(*conditions)
            .order_by(Orders.order_date.desc(), Orders.id.desc())   # the id breaks ties so pages never repeat
            .limit(limit)
            .offset((page - 1) * limit)
        )

        return {
            "items": result.scalars().all(),
            "page": page,
            "limit": limit,
            "total": total,
            "pages": max(1, -(-total // limit)),
        }


    async def create_order_items(
            self,
            *,
            order_id: UUID,
            cart_items: list | None = None,
            product=None,                 # buy now: pass the product instead of cart_items
            quantity: int = 1,            # only used with product
            colour: str | None = None,    # only used with product
        ) -> None:

        # exactly one of the two must be given
        if (cart_items is None) == (product is None):
            raise ValueError("Pass either cart_items or product, not both and not neither")

        if product is not None:
            # Buy now: a single product, no cart
            self.session.add(
                OrderItem(
                    order_id=order_id,
                    product_id=product.id,
                    quantity=quantity,
                    unit_price=product.price,
                    subtotal=product.price * quantity,
                    item_name=product.title,
                    colour=colour,
                )
            )
        else:
            # Cart checkout: unchanged
            for item in cart_items:

                if item.item_type == "product":
                    unit_price = item.product.price
                    item_name = item.product.title

                else:
                    unit_price = item.vehicle.price
                    item_name = f"{item.vehicle.make} {item.vehicle.model} {item.vehicle.year}"

                subtotal = unit_price * item.quantity

                order_item = OrderItem(
                    order_id=order_id,
                    product_id=item.product_id if item.item_type == "product" else None,
                    quantity=item.quantity,
                    unit_price=unit_price,
                    subtotal=subtotal,
                    item_name=item_name,
                    colour=item.colour,
                )

                self.session.add(order_item)

        await self.session.flush()