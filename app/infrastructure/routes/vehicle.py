from fastapi import APIRouter, Depends,UploadFile,File
from uuid import UUID
from typing import Optional,Union,Annotated

from app.presentation.schemas.base import VehicleCreate
from app.core.exceptions.exception import ProductNotFoundException
from app.domain.services.vehicle_service import VehicleService
from app.domain.services.image_service import ImageService
from app.infrastructure.factory.product_factory import get_vehicle_service as vehicleFactory
from app.presentation.schemas.filters import VehicleSearchParams
from pydantic import WithJsonSchema



router = APIRouter(prefix="/vehicles", tags=["Vehicle"])

# @router.get("/",)
# async def get_vehicles(service:VehicleService = Depends(vehicleFactory)):
#     return await service.get_vehicles()

@router.post("/",)
async def create_vehicle(vehicle:VehicleCreate,
                         service:VehicleService = Depends(vehicleFactory)):  
    return await service.create(vehicle)


@router.get("/makes")
async def get_vehicle_makes(
    make: str | None = None,
    service: VehicleService = Depends(vehicleFactory),):
    return await service.get_vehicle_makes(make)

@router.get("/{vehicle_id}",)
async def get_vehicle_by_id(vehicle_id:str, service:VehicleService = Depends(vehicleFactory)):
    vehicle = await service.get_by_id_or_slug(vehicle_id)
    return vehicle

@router.post("/category",)
async def create_category(category_name:str, service:VehicleService = Depends(vehicleFactory)):
    return await service.create_category(category_name)



@router.get("/",)
async def search_vehicles(
    query: Optional[str] = None,
    category: Optional[str] = None,
    make: Optional[str] = None,
    year: Optional[int] = None,
    min_mileage: Optional[int] = None,
    max_mileage: Optional[int] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    fuel_type: Optional[str] = None,
    transmission: Optional[str] = None,
    body_type: Optional[str] = None,
    page: int = 1,
    limit: int = 20,
    service: VehicleService = Depends(vehicleFactory),
):
    params = VehicleSearchParams(
        query=query,
        category=category,
        make=make,
        year=year,
        min_mileage=min_mileage,
        max_mileage=max_mileage,
        min_price=min_price,
        max_price=max_price,
        fuel_type=fuel_type,
        transmission=transmission,
        body_type=body_type,
        page=page,
        limit=limit,
    )

    return await service.search_vehicles(params)
