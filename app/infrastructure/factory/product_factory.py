from fastapi import Depends
from app.domain.repositories.product_repo import ProductRepository
from app.domain.repositories.vehicle_repo import VehicleRepository
from app.domain.services.product_service import ProductService
from app.domain.services.vehicle_service import VehicleService
from app.database import get_db


def get_product_service(session=Depends(get_db)):
        product_repo = ProductRepository(session)
        service = ProductService(product_repo)
        return service
    
def get_vehicle_service(session=Depends(get_db)):
        vehicle_repo = VehicleRepository(session)
        service = VehicleService(vehicle_repo)
        return service