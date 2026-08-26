from app.presentation.schemas.type import PaymentType
from app.domain.repositories.payment_repo import PaymentRepository
from app.domain.repositories.cart_repo import CartRepository
from app.domain.services.payment_service import PaymentService
from app.domain.repositories.address_repo import AddressRepository
from app.infrastructure.factory.payment_provider_factory import (get_payment_provider,)
from fastapi import Depends
from app.database import get_db



def PaymentFactory(session=Depends(get_db)) -> PaymentService:
    payment_repo = PaymentRepository(session=session)
    cart_repo = CartRepository(session=session)
    add_repo = AddressRepository(session)
    provider = get_payment_provider(PaymentType.PAYSTACK)

    service = PaymentService(
        payment_repo,
        cart_repo,
        add_repo,
        provider
        )
    
    return service



