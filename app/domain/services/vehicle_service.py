from typing import Any, Union
from uuid import UUID
from app.presentation.schemas.base import VehicleCreate,VehicleResponse
from app.core.exceptions.exception import ProductNotFoundException
from app.domain.interfaces.product_interface import IProductRepository
from app.utils.slug import generate_slug


class VehicleService:
    def __init__(self,repo:IProductRepository):
        self.repo = repo
        self.session = self.repo.session # Shared session for transactional integrity across repos

    async def get_vehicle(self):
        products = await self.repo.get_products()
        return products

    async def create(self,vehicle_data:VehicleCreate) -> VehicleResponse:
        vehicle_data.slug = await generate_slug(f"{vehicle_data.make} {vehicle_data.model} {vehicle_data.year}")
        vehicle = await self.repo.create(vehicle_data)
        await self.session.commit()
        await self.session.refresh(vehicle)
        return VehicleResponse.model_validate(vehicle)
    
    async def get_by_id_or_slug(self,identifier:str) -> VehicleResponse | None:
        product = await self.repo.findById(identifier=identifier)
        if product is None:
            raise ProductNotFoundException()
        return VehicleResponse.model_validate(product)
    
    async def filter_vehicles(self,filters:dict):
        vehicles_result = await self.repo.filter_items(filters)
        return vehicles_result
