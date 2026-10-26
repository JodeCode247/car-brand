from uuid import UUID
from typing import Any, Dict, List
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.models.business import Business
from app.infrastructure.models.vehicle_image import VehicleImage
from app.domain.repositories.vehicle_repo import VehicleRepository
from app.domain.repositories.business_repo import BusinessRepository
from app.domain.services.image_service import ImageService
from app.presentation.schemas.business import (
    BusinessVehicleCreate,
    BusinessVehicleResponse,
    BusinessRegister,
)
from app.core.security.auth import hash_password, verify_password
from app.core.security.jwt_verify import get_tokens
from app.core.exceptions.exception import (UserNotFoundException,AppException,
                                           DuplicateEmailException,ItemExistsException)
from app.utils.slug import generate_slug

import logging

logger = logging.getLogger(__name__)

class BusinessService:

    def __init__(self,repository: BusinessRepository,session: AsyncSession,vehicle_repository: VehicleRepository):
        self.repository = repository
        self.vehicle_repository = vehicle_repository
        self.session = session

    async def register(self,data: BusinessRegister,) -> Business:
        existing = await self.repository.get_business_by_email(data.email)
        if existing:
            raise DuplicateEmailException("Business email already exists")
        business_slug = generate_slug(data.business_name)
        
        business_name_exist = await self.repository.get_by_slug(business_slug)
        if business_name_exist:
            raise AppException("Business name already exists")

        hashed_password = hash_password(data.password)
        data.password = hashed_password
        data.slug = business_slug
        business = await self.repository.create_business(data)
        if not business:
            raise AppException("Failed to create business")
        
        await self.repository.commit()
        return business
    


    async def login(self,email: str,password: str,) -> dict:
        email = str(email).strip().lower()
        business = await self.repository.get_business_by_email(email)
        if not business:
            raise UserNotFoundException()
        if not business.is_active:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Business account is deactivated. Please contact support for assistance.",
                )
        if not verify_password(password,business.password,):
            raise UserNotFoundException()
        
        tokens = await get_tokens({
            "sub":str(business.id),
            "email":business.email,
            "role":business.role,
            "account_type":"business",         
        })

        tokens["sub"] = business.id        
        return tokens

    async def get_business_vehicles(
            self,
            business_id: UUID,
        ):
            return await self.repository.get_business_vehicles(
                business_id=business_id,
            )

    async def get_business(
        self,
        business_id: UUID,
    ) -> Business:
        business = await self.repository.get_business_by_id(business_id)
        if not business:
            raise UserNotFoundException()
        return business

    async def create_vehicle(
        self,
        business_id: UUID,
        data: BusinessVehicleCreate,
    ) -> BusinessVehicleResponse:
        vehicle_name = f"{data.make} {data.model}"
        vehicle_slug = generate_slug(vehicle_name)
        vehicle_exist = await self.vehicle_repository.find_by_id_or_slug(vehicle_slug)

        if vehicle_exist is None:
            raise AppException("Vehicle not created yet")
        
        business_vehicle_name = f"{vehicle_name} {data.year}"
        
        business_vehicle_exist = await self.repository.get_vehicle_by_name(name=business_vehicle_name,
                                                                           business_id=business_id)
        if business_vehicle_exist:
            raise ItemExistsException("Vehicle already created")
        
        data.slug = vehicle_slug     
        vehicle = await self.repository.create_vehicle(data=data,business_id=business_id,vehicle_id=vehicle_exist.id)
        await self.repository.commit()
        return BusinessVehicleResponse.model_validate(vehicle)


    async def create_vehicle_with_images(
        self,
        business_id: UUID,
        data: BusinessVehicleCreate,
        files: list[Any],
        image_service: ImageService,
    ):
        if not files:
            raise AppException("At least one vehicle image is required")

        image_results_list: list = []

        try:
            image_results_list = await image_service.upload_images(
                files=files, folder=f"business_vehicles/{business_id}",
            )

            vehicle_response = await self.create_vehicle(business_id=business_id, data=data)
            await self.upload_vehicle_image(
                business_id=business_id,
                vehicle_id=vehicle_response.id,
                image_results_list=image_results_list,
            )
            await self.session.commit()

        except Exception as e:
            await self.session.rollback()

            if image_results_list:
                try:
                    await image_service.delete_images(uploaded=image_results_list)
                except Exception:
                    logger.exception("Failed to clean up orphaned images")

            if isinstance(e, AppException):
                raise

            logger.exception("Failed to create vehicle with images")
            raise AppException("Failed to create vehicle") from e

        return vehicle_response
    

    async def upload_vehicle_image(
        self,
        business_id: UUID,
        vehicle_id: UUID,
        image_results_list: List[Dict[str, Any]],
    ) -> None:
        vehicle = await self.repository.get_vehicle(business_id, vehicle_id)
        if not vehicle:
            raise AppException("Vehicle not found or does not belong to the business")

        # Validate everything first, so we never save half the images
        for image in image_results_list:
            if not image.get("url") or not image.get("identifier"):
                logger.error("Image upload result is missing url or identifier: %s", image)
                raise AppException("Image upload failed. Please try again.")

        for index, image in enumerate(image_results_list):
            await self.repository.add_vehicle_image(
                vehicle_id=vehicle.id,
                image_url=image["url"],
                storage_key=image["identifier"],
                is_primary=index == 0,
                sort_order=index,
            )

    async def delete_vehicle_image(
        self,
        business_id: UUID,
        image_id: UUID,
        image_service: ImageService,
    ) -> None:
        image = await self.repository.get_vehicle_image(business_id, image_id)
        if not image:
            raise AppException("Vehicle image not found or does not belong to the business")

        # Copy what we need now: ORM attributes expire after commit
        vehicle_id = image.vehicle_id
        was_primary = image.is_primary
        stored = {"url": image.image_url, "identifier": image.storage_key}

        await self.repository.delete_vehicle_image(image)

        # Promote the next image if we just removed the primary one
        if was_primary:
            next_image = await self.repository.get_first_vehicle_image(
                vehicle_id=vehicle_id,
                exclude_id=image_id,
            )
            if next_image:
                next_image.is_primary = True

        await self.repository.commit()

        # Storage cleanup AFTER the commit, and never fail the request over it
        try:
            await image_service.delete_images(uploaded=[stored])
        except Exception:
            logger.warning("Could not delete image %s from storage", stored["identifier"], exc_info=True)

    
    
    async def get_vehicles(self,params):
        return await self.repository.get_all_vehicles(params=params)


    async def filter_business_vehicle(self,business_slug:str,params):
        business = await self.repository.get_by_slug(business_slug)

        if not business:
            raise AppException("Business not found")
        vehicles = await self.repository.get_business_inventory(
            business_id=business.id,
            params=params,
        )
        return vehicles