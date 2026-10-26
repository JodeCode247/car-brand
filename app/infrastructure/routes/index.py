from app.infrastructure.routes import (product,orders,cart,
                                       users,vehicle,business,webhooks)
from fastapi import FastAPI
from app.core.config import settings

def register_routes(app:FastAPI):
    app.include_router(cart.router)
    app.include_router(product.router)
    app.include_router(users.router)
    app.include_router(vehicle.router)
    app.include_router(orders.router)
    app.include_router(business.router)
    app.include_router(webhooks.router)
    