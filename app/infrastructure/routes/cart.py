from fastapi import APIRouter, Depends,Response,status,HTTPException
from typing import Optional
from app.presentation.schemas.filters import CartItemAddRequest
from app.domain.services.cart_service import CartService
from app.utils.dependencies.cart import get_cart_id
from app.presentation.schemas.orders import CreateOrderSchema
from app.infrastructure.factory.cart_factory import CartFactory
from app.infrastructure.factory.payment_factory import PaymentFactory
from app.domain.services.payment_service import PaymentService
from app.infrastructure.middleware.authentication import IsAuthenticated

from uuid import UUID

router = APIRouter(prefix="/cart", tags=["Carts"])


@router.get('/me')
async def get_cart_endpoint(
    cart_id:Optional[UUID] | None=Depends(get_cart_id),
    service: CartService = Depends(CartFactory)):
    # Pass cart_id directly to the instantiated Service class
    if cart_id is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Cart not found") 
    return await service.get_cart(cart_id)

@router.post('/item/add')
async def add_item_to_cart(
                      response:Response,
                      payload: CartItemAddRequest,
                      cart_id:Optional[UUID] | None=Depends(get_cart_id),
                      service: CartService = Depends(CartFactory)
                      ):
    cart = await service.add_to_cart(
        cart_id=cart_id,
        quantity=payload.quantity,
        product_id=payload.product_id,
        vehicle_id=payload.vehicle_id,
        colour= payload.colour
    )
    if not cart:
        raise HTTPException(status_code=400, detail="Unable to process cart addition")
    response.set_cookie(key="cart_id",value=str(cart.id),httponly=True,samesite="lax",max_age=2592000 ) # 30 days)
    return {
        "message":"Product added to cart successfully ",
        "cart":cart
        }

@router.put("/item/increase/{cart_item_id}")
async def increase_item_quantity(
    cart_item_id: UUID,
    cart_id: UUID = Depends(get_cart_id),
    service: CartService = Depends(CartFactory),
):
    cart = await service.increase_item_quantity(
        cart_id=cart_id,
        item_id=cart_item_id,
    )

    if not cart:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unable to process cart item quantity decrease",
        )

    return cart


@router.put("/item/decrease/{cart_item_id}")
async def decrease_item_quantity(
    cart_item_id: UUID,
    cart_id: UUID = Depends(get_cart_id),
    service: CartService = Depends(CartFactory),
):
    cart = await service.decrease_item_quantity(
        cart_id=cart_id,
        item_id=cart_item_id,
    )

    if not cart:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unable to process cart item quantity decrease",
        )

    return cart

@router.delete('/item/clear')
async def clear_cart(cart_id:Optional[UUID] | None=Depends(get_cart_id),service: CartService = Depends(CartFactory)):
    cart = await service.clear_cart(cart_id=cart_id)
    if not cart:
        raise HTTPException(status_code=400, detail="Unable to process cart clearing")
    return {
        "message":"Cart cleared successfully ",
        "cart":cart
    }

@router.delete('/item/delete/{cart_item_id}')
async def delete_item(cart_item_id:UUID ,cart_id:Optional[UUID] | None=Depends(get_cart_id),service: CartService = Depends(CartFactory)):
    cart = await service.remove_item_from_cart(cart_id=cart_id,cart_item_id=cart_item_id)
    if not cart:
        raise HTTPException(status_code=400, detail="Unable to process cart item deletion")
    return {
        "message":"Product removed from cart successfully ",
        "cart":cart
    }

@router.post("/checkout")
async def checkout(
    data: CreateOrderSchema,
    service:PaymentService  = Depends(PaymentFactory),
    auth_user: dict = Depends(IsAuthenticated),
):
    return await service.initialize_checkout(
        user_id=auth_user.id,
        customer_email=auth_user.email,
        data=data,
    )

@router.post("/buy-now")
async def buy_now(data: CreateOrderSchema,
    service:PaymentService  = Depends(PaymentFactory),
    auth_user: dict = Depends(IsAuthenticated),):
    pass
