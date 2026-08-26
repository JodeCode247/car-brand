from decimal import Decimal
from datetime import date
from uuid import UUID

from sqlalchemy import select , update
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.models.payment import Payments
from app.presentation.schemas.type import PaymentStatus


class PaymentRepository:

    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(
        self,
        *,
        user_id: UUID,
        email: str,
        reference: str,
        amount: Decimal,
        provider: str,
        payment_type: str,
        delivery_date: date,
        shipping_method: str,
    ) -> Payments:

        payment = Payments(
            user_id=user_id,
            email=email,
            reference=reference,
            amount=amount,
            currency="NGN",
            provider=provider,
            payment_type=payment_type,
            delivery_date=delivery_date,
            shipping_method=shipping_method,
            status=PaymentStatus.PENDING,
        )

        self.session.add(payment)
        await self.session.flush()
        return payment
    
    async def update_payment_status(self,payment_id:UUID,status)-> None:
        stmt = update(Payments).where(Payments.id == payment_id).values(status=status)
        result = await self.session.execute(stmt)
        await self.session.flush()
        return None

    async def get_by_reference(self,reference: str,) -> Payments | None:

        stmt = (
            select(Payments)
            .where(Payments.reference == reference)
            .with_for_update()
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()