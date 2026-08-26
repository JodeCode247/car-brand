from fastapi import APIRouter, Depends
from app.infrastructure.factory.order_factory import OrderFactory
from app.domain.services.order_service import OrderService
from app.presentation.schemas.orders import OrderSchema
from fastapi import Query
from app.infrastructure.middleware.authentication import IsAllowed
from uuid import UUID
from app.presentation.schemas.orders import UpdateOrderStatusRequest
from app.presentation.schemas.type import OrderStatus,CheckoutType

router = APIRouter(prefix='/admin/xs/',tags=["Orders"])



#Admin Order routes
@router.get("/order")
async def get_all_orders(page: int = Query(1, ge=1),
        limit: int = Query(20, ge=1, le=100),
        status: OrderStatus | None = None,
        payment_status: str | None = None,
        search: str | None = None,
        service: OrderService = Depends(OrderFactory),auth: UUID = Depends(IsAllowed(["admin"]))):
    return await service.get_all_orders(
        page=page,
        limit=limit,
        status=status,
        payment_status=payment_status,
        search=search)

@router.get("/orders/{order_id}")
async def get_order_by_id(order_id: UUID, service: OrderService = Depends(OrderFactory),auth: UUID = Depends(IsAllowed(["admin"]))):
    return await service.get_order_by_id(order_id=order_id)

@router.put("/orders/{order_id}")
async def update_order_status(order_id: UUID, payload: UpdateOrderStatusRequest, service: OrderService = Depends(OrderFactory),auth: UUID = Depends(IsAllowed(["admin"]))):
    return await service.update_order_status(order_id, payload.status)

@router.delete("/orders/{order_id}")
async def delete_order(order_id: UUID, service: OrderService = Depends(OrderFactory),auth: UUID = Depends(IsAllowed(["admin"]))):
    return await service.delete_order(order_id)