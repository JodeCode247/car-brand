from fastapi import APIRouter, Depends
from app.infrastructure.factory.order_factory import OrderFactory
from app.domain.services.order_service import OrderService
from app.presentation.schemas.orders import CreateOrderSchema
from fastapi import Query
from app.infrastructure.middleware.authentication import IsAuthenticated,IsAllowed


from uuid import UUID

router = APIRouter(prefix='/orders',tags=["Orders"])

@router.post("/")
async def create_order(data: CreateOrderSchema,user_id: UUID = Depends(IsAuthenticated), service:OrderService=Depends(OrderFactory)):
    return service.create_order(user_id=user_id, data=data)

@router.get("/{order_id}")
async def get_order(order_id: UUID, user_id: UUID = Depends(IsAuthenticated), service: OrderService = Depends(OrderFactory)):
    return await service.get_order_by_id(user_id=user_id, order_id=order_id)

@router.get("/")
async def get_orders(page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    status: str | None = None,
    payment_status: str | None = None,
    search: str | None = None,
    user_id: UUID = Depends(IsAuthenticated), service: OrderService = Depends(OrderFactory)
    ):
    return await service.get_my_orders(
        customer_id=user_id,
        page=page,
        limit=limit,
        status=status,
        payment_status=payment_status,
        search=search)

