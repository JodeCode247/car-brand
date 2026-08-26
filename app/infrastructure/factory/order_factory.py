from fastapi import Depends
from app.domain.services.order_service import OrderService
from app.domain.repositories.order_repo import OrderRepository
from app.domain.repositories.address_repo import AddressRepository
from app.domain.repositories.cart_repo import CartRepository
from app.database import get_db


def OrderFactory(session=Depends(get_db)):
    order_repo = OrderRepository(session=session)
    addressrepo = AddressRepository(session=session)
    cartrepo = CartRepository(session=session)

    service = OrderService(order_repo,addressrepo,cartrepo)

    return service