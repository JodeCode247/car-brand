from fastapi import APIRouter, Depends,UploadFile,File
from uuid import UUID
from typing import Optional,Union,Annotated

from app.presentation.schemas.base import VehicleCreate
from app.core.exceptions.exception import ProductNotFoundException
from app.domain.services.vehicle_service import VehicleService
from app.infrastructure.factory.storage_factory import get_image_service
from app.domain.services.image_service import ImageService
from app.infrastructure.factory.product_factory import get_vehicle_service as vehicleFactory
from app.presentation.schemas.filters import VehicleFilterParams
from pydantic import WithJsonSchema


SwaggerImage = Annotated[
    UploadFile, 
    WithJsonSchema({"type": "string", "format": "binary"})
]

router = APIRouter(prefix="/vehicles", tags=["Vehicle"])

@router.get("/",)
async def get_vehicles(service:VehicleService = Depends(vehicleFactory)):
    return await service.get_vehicle()

@router.post("/",)
async def create_product(vehicle:VehicleCreate=Depends(VehicleCreate.as_form),
                         service:VehicleService = Depends(vehicleFactory),
                         image_service: ImageService = Depends(get_image_service),
                         images: list[SwaggerImage] = File(...)):
    image_urls = []
    if images:
        image_urls = await image_service.upload_images(images,
                                                     folder="vehicles")
        vehicle.images = image_urls
    
    return await service.create(vehicle)

@router.get("/{vehicle_id}",)
async def get_vehicle_by_id(vehicle_id:str, service:VehicleService = Depends(vehicleFactory)):
    vehicle = await service.get_by_id_or_slug(vehicle_id)
    if vehicle is None:
        raise ProductNotFoundException("Vehicle not found")
    return vehicle

@router.get("/search/")
async def search_vehicles(params:VehicleFilterParams=Depends(),service:VehicleService=Depends(vehicleFactory)):
    #params:VehicleFilterParams=Depends(), this takes the filter parameters from the url , 
    #this id done by fast api automatically and merge it with my VehicleFilterParams pydantic class
    #Clean the data into pure python dictionary
    filter_dict = params.model_dump(exclude=None)
    return await service.filter_vehicles(filter_dict)





