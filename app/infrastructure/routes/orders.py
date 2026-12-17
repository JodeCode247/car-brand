from fastapi import APIRouter, Depends,Query
from app.infrastructure.factory.order_factory import OrderFactory
from app.domain.services.order_service import OrderService
from app.domain.services.payment_service import PaymentService
from app.infrastructure.factory.payment_factory import PaymentFactory
from app.presentation.schemas.orders import CreateOrderSchema,BuyNowSchema
from app.infrastructure.middleware.authentication import IsAuthenticated,IsAllowed
from typing import Optional

from uuid import UUID

router = APIRouter(prefix='/orders',tags=["Orders"])

@router.post("/checkout")
async def create_order_checkout(data: CreateOrderSchema, service:PaymentService  = Depends(PaymentFactory),auth_user: dict = Depends(IsAuthenticated)):
    return await service.initialize_checkout(
        user_id=auth_user["id"],
        customer_email=auth_user["email"],
        data=data,
    )

@router.get("/{order_id}")
async def get_order(order_id: UUID, auth_user: dict  = Depends(IsAuthenticated), service: OrderService = Depends(OrderFactory)):
    return await service.get_order_by_id(user_id=auth_user["id"], order_id=order_id)

from datetime import date
from fastapi import HTTPException, Query


@router.get("/")
async def get_orders(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    status: Optional[str] = None,
    date_from: Optional[date] = None,
    date_to: Optional[date] = None,
    current_user: dict = Depends(IsAuthenticated),
    service: OrderService = Depends(OrderFactory),
):
    if date_from and date_to and date_from > date_to:
        raise HTTPException(status_code=400, detail="date_from must be on or before date_to")

    return await service.get_my_orders(
        customer_id=current_user["id"],
        page=page,
        limit=limit,
        status=status,
        date_from=date_from,
        date_to=date_to,
    )

@router.post("/buy-now")
async def buy_now(
    data: BuyNowSchema,
    service: PaymentService = Depends(PaymentFactory),
    auth_user: dict = Depends(IsAuthenticated),
):
    return await service.initialize_buy_now(
        user_id=auth_user["id"],
        customer_email=auth_user["email"],
        data=data,
    )
