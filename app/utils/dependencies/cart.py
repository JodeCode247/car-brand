from fastapi import Request
from uuid import UUID
from app.core.exceptions.exception import CartNotFoundException

async def get_cart_id(request:Request):
    cart_id = request.cookies.get("cart_id")
    if not cart_id:
        return None
    try:
        return UUID(cart_id)
    except ValueError:
        return None