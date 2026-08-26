from fastapi import Depends
from app.domain.repositories.cart_repo import CartRepository
from app.domain.services.cart_service import CartService

from app.database import get_db


def CartFactory(session=Depends(get_db)):
    cart_repo = CartRepository(session)
    cart_service = CartService(cart_repo)

    return cart_service
