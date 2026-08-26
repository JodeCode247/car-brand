from fastapi import APIRouter, Depends,Response,status,HTTPException
from typing import Optional
from app.presentation.schemas.base import CartItemResponse
from app.presentation.schemas.filters import CartItemAddRequest
from app.domain.services.cart_service import CartService
from app.utils.dependencies.cart import get_cart_id
from app.infrastructure.factory.cart_factory import CartFactory
from app.infrastructure.middleware.authentication import IsAuthenticated
from app.infrastructure.models.users import Users as UserModel

from uuid import UUID
from typing import Union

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
        color= payload.color
    )
    if not cart:
        raise HTTPException(status_code=400, detail="Unable to process cart addition")
    response.set_cookie(key="cart_id",value=str(cart.id),httponly=True,samesite="lax",max_age=2592000 ) # 30 days)
    return {
        "message":"Product added to cart successfully ",
        "cart":cart
        }

@router.put('/item/decrease/{cart_item_id}')
async def decrease_item_quantity(
    cart_item_id: UUID,
    cart_id: Optional[UUID] = Depends(get_cart_id),
    service: CartService = Depends(CartFactory)
):
    cart = await service.decrease_item_quantity(cart_id=cart_id, item_id=cart_item_id)
    
    if not cart:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="Unable to process cart item quantity decrease"
        )
        
    return {
        "message": "Product quantity decreased successfully",
        "cart": cart
    }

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
    cart = await service.remove_item_from_cart(cart_id=cart_id,item_id=cart_item_id)
    if not cart:
        raise HTTPException(status_code=400, detail="Unable to process cart item deletion")
    return {
        "message":"Product removed from cart successfully ",
        "cart":cart
    }

@router.post('/item/checkout')
async def cart_checkout(user:UUID=Depends(IsAuthenticated),cart_id:UUID | None=Depends(get_cart_id),service: CartService = Depends(CartFactory)):
    return await service.cart_checkout(cart_id)