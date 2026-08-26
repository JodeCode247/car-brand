from fastapi import Request
from uuid import UUID
from app.core.exceptions.exception import CartNotFoundException

async def get_cart_id(request:Request):
    cart_id = request.cookies.get("cart_id")
    print(f"Retrieved cart_id from cookies: {cart_id}")  # Debugging line
    if not cart_id:
        return None
    try:
        return UUID(cart_id)
    except ValueError:
        return None