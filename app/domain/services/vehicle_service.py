from typing import Any, Union
from uuid import UUID
from app.presentation.schemas.base import VehicleCreate,VehicleResponse
from app.core.exceptions.exception import ProductNotFoundException,ItemExistsException,AppException
from app.domain.repositories.vehicle_repo import VehicleRepository
from app.utils.slug import generate_slug


class VehicleService:
    def __init__(self,repo:VehicleRepository):
        self.repo = repo
        self.session = self.repo.session # Shared session for transactional integrity across repos

    async def get_vehicles(self):
        vehicles = await self.repo.get_vehicles()
        return vehicles

    async def create(self,vehicle_data:VehicleCreate) -> VehicleResponse:
        category_name = " ".join(vehicle_data.category.split()).title()  # Normalize category name
        print(f"Normalized category name: '{category_name}'")  # Debugging line

        category = await self.repo.get_category_by_name(category_name)

        if not category:
            raise ProductNotFoundException(f"Category '{category_name}' not found or Category is required for creating a vehicle.")
        
        slug = generate_slug(f'{vehicle_data.make} {vehicle_data.model}')
        slug_exist = await self.repo.find_by_id_or_slug(slug)
        if slug_exist:
            raise ItemExistsException(f"Vehicle with slug '{slug}' already exists.")
        vehicle_data.slug = slug
        
        vehicle = await self.repo.create(vehicle_data, category_id=category.id)
        await self.session.commit()
        await self.session.refresh(vehicle)
        return vehicle


    async def get_by_id_or_slug(self,identifier:str) -> VehicleResponse | None:
        vehicle = await self.repo.find_by_id_or_slug(identifier=identifier)
        if vehicle is None:
            raise ProductNotFoundException()
        return vehicle
    
    
    async def create_category(self,category_name:str):
        category_name = category_name.strip()

        if not category_name:
            raise AppException("Category name cannot be empty.")

        if len(category_name) < 3 or len(category_name) > 50:
            raise AppException("Category name must be between 3 and 50 characters.")

        if not all(char.isalpha() or char in " -&" for char in category_name):
            raise AppException(
                "Category name can only contain letters, spaces, hyphens, and '&'."
            )

        category_name = " ".join(category_name.split()).title()
        
        category = await self.repo.get_category_by_name(category_name)
        if category:
            raise ItemExistsException(f"Category '{category_name}' already exists.")
        slug = generate_slug(category_name)
        new_category = await self.repo.create_category(category_name, slug)
        await self.session.commit()
        await self.session.refresh(new_category)
        return new_category

    async def get_vehicle_makes(self, make: str | None = None):
        if make is None:
            return await self.repo.get_vehicle_makes()

        return await self.repo.get_vehicle_models(make=make)
    
    async def search_vehicles(self,params):
        return await self.repo.search_vehicles(params=params)
