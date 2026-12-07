from typing import Optional
from uuid import UUID

from sqlalchemy import select,or_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload,joinedload

from app.infrastructure.models.business import Business
from app.infrastructure.models.business_member import BusinessMember
from app.infrastructure.models.business_vehicle import BusinessVehicle
from app.infrastructure.models.vehicle_image import VehicleImage
from app.infrastructure.models import VehicleModels,VehicleCategory
from app.presentation.schemas.business import (BusinessRegister,BusinessMemberCreate,BusinessVehicleCreate,BusinessVehicleResponse)
from app.presentation.schemas.filters import VehicleSearchParams


class BusinessRepository:

    def __init__(self, session: AsyncSession):
        self.session = session

    async def create_business(
        self,
        data: BusinessRegister,
    ) -> Business:
        business = Business(
            name=data.business_name,
            email=data.email,
            first_name = data.first_name,
            last_name = data.last_name,
            slug = data.slug,
            password=data.password,
            phone_number=data.phone_number,
            description=data.description,
            address=data.address,
            location=data.city,
            country=data.country,
        )
        self.session.add(business)
        await self.session.flush()
        await self.session.refresh(business)

        return business
    

    async def get_by_slug(self,business_slug) -> Optional[Business]:
        result = await self.session.execute(
            select(Business)
            .where(Business.slug == business_slug)
        )

        return result.scalar_one_or_none()
    
    async def get_business_by_id(
        self,
        business_id: UUID,
    ) -> Optional[Business]:

        result = await self.session.execute(
            select(Business)
            .where(Business.id == business_id)
        )

        return result.scalar_one_or_none()

    async def get_business_by_email(
        self,
        email: str,
    ) -> Optional[Business]:

        result = await self.session.execute(
            select(Business)
            .where(Business.email == email)
        )

        return result.scalar_one_or_none()

    async def create_member(
        self,
        business_id: UUID,
        data: BusinessMemberCreate,
    ) -> BusinessMember:
        member = BusinessMember(
            business_id=business_id,
            first_name=data.first_name.strip() if data.first_name else None,
            last_name=data.last_name.strip() if data.last_name else None,
            email=data.email,
            password=data.password,
            phone_number=(
                data.phone_number.strip()
                if data.phone_number
                else None
            ),
        )

        self.session.add(member)
        await self.session.flush()
        await self.session.refresh(member)

        return member

    async def get_member_by_email(
        self,
        business_id: UUID | None,
        email: str,
    ) -> Optional[BusinessMember]:
        
        if business_id:
            result = await self.session.execute(
                select(BusinessMember)
                .where(
                    BusinessMember.business_id == business_id,
                    BusinessMember.email == email,
                )
            )
        else:
            result = await self.session.execute(
                select(BusinessMember)
                .where(
                    BusinessMember.email == email,
                )
            )
        return result.scalar_one_or_none()

    async def get_member_by_id(
        self,
        business_id: UUID,
        member_id: UUID,
    ) -> Optional[BusinessMember]:

        result = await self.session.execute(
            select(BusinessMember)
            .where(
                BusinessMember.id == member_id,
                BusinessMember.business_id == business_id,
            )
        )

        return result.scalar_one_or_none()

    async def get_members(
        self,
        business_id: UUID,
    ) -> list[BusinessMember]:

        result = await self.session.execute(
            select(BusinessMember)
            .where(
                BusinessMember.business_id == business_id
            )
            .order_by(BusinessMember.created_at.desc())
        )

        return list(result.scalars().all())

    async def create_vehicle(
        self,
        business_id,
        vehicle_id,
        data: BusinessVehicleCreate,
    ) -> BusinessVehicle:
        vehicle = BusinessVehicle(
            business_id=business_id,
            vehicle_id=vehicle_id,
            name = f"{data.make} {data.model} {data.year}",
            price=data.price,
            mileage=data.mileage,
            discount=data.discount,
            color=(data.color.strip() if data.color else None),
            vin=(data.vin.strip().upper() if data.vin else None),
        )

        self.session.add(vehicle)
        await self.session.flush()
        await self.session.refresh(vehicle)

        return vehicle
    
    async def get_vehicle_by_name(self,name:str,business_id:UUID)-> Optional[BusinessVehicle]:
        stmt = select(BusinessVehicle).where(BusinessVehicle.name == name,
                                             BusinessVehicle.business_id == business_id
                                             )

        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
    
    


    async def get_business_vehicles(self, business_id: UUID):
        stmt = (
            select(BusinessVehicle)
            .options(
                selectinload(BusinessVehicle.vehicle_model),
                selectinload(BusinessVehicle.images),  # <-- Load the images relationship
            )
            .where(BusinessVehicle.business_id == business_id)
            .order_by(BusinessVehicle.created_at.desc())
        )

        result = await self.session.execute(stmt)
        return result.scalars().unique().all()
        

    async def get_vehicle(
        self,
        business_id: Optional[UUID],
        vehicle_id: UUID,
    ) -> Optional[BusinessVehicle]:
        
        if business_id is None and vehicle_id:
                result = await self.session.execute(
                select(BusinessVehicle)
                .where(
                    BusinessVehicle.id == vehicle_id,
                )
                .options(
                    selectinload(BusinessVehicle.images),
                )
            )
        else:
            result = await self.session.execute(
                select(BusinessVehicle)
                .where(
                    BusinessVehicle.id == vehicle_id,
                    BusinessVehicle.business_id == business_id,
                )
                .options(
                    selectinload(BusinessVehicle.images),
                )
            )

        return result.scalar_one_or_none()

    async def add_vehicle_image(
        self,vehicle_id:UUID,
        image_url:str,
        storage_key:str,
        is_primary:bool=False,
        sort_order:int=0
    ) -> VehicleImage:
        
        image = VehicleImage(
                vehicle_id=vehicle_id,
                image_url=image_url,
                storage_key=storage_key,
                is_primary=is_primary,
                sort_order=sort_order,  # Default sort order; you can adjust this as needed
            )

        self.session.add(image)
        await self.session.flush()
        await self.session.refresh(image)

        return image
    
  

    async def get_first_vehicle_image(
            self,
            vehicle_id: UUID,
            exclude_id: Optional[UUID] = None,
        ) -> Optional[VehicleImage]:
            """Return the vehicle's first image by sort order, or None if it has none."""
            stmt = select(VehicleImage).where(VehicleImage.vehicle_id == vehicle_id)

            if exclude_id is not None:
                stmt = stmt.where(VehicleImage.id != exclude_id)

            stmt = stmt.order_by(
                VehicleImage.sort_order.asc(),
                VehicleImage.id.asc(),  # tie-breaker, so the result is always the same
            ).limit(1)

            result = await self.session.execute(stmt)
            return result.scalar_one_or_none()

    async def get_vehicle_images(
        self,
        business_id: UUID,
        vehicle_id: UUID,
        ) -> list[VehicleImage]:

        result = await self.session.execute(
            select(VehicleImage)
            .join(
                BusinessVehicle,
                VehicleImage.vehicle_id == BusinessVehicle.id,
            )
            .where(
                VehicleImage.vehicle_id == vehicle_id,
                BusinessVehicle.business_id == business_id,
            )
            .order_by(VehicleImage.sort_order.asc())
        )

        return result.scalars().all()
    
    async def get_vehicle_image(
        self,
        business_id: UUID,
        image_id: UUID,
    ) -> Optional[VehicleImage]:

        result = await self.session.execute(
            select(VehicleImage)
            .join(
                BusinessVehicle,
                VehicleImage.vehicle_id == BusinessVehicle.id,
            )
            .where(
                VehicleImage.id == image_id,
                BusinessVehicle.business_id == business_id,
            )
        )

        return result.scalar_one_or_none()

    
    async def delete_vehicle_image(
        self,
        image: VehicleImage,
    ) -> None:

        await self.session.delete(image)
        await self.session.flush()


    async def commit(self) -> None:
        await self.session.commit()

    async def rollback(self) -> None:
        await self.session.rollback()

    async def get_business_inventory(
        self,
        business_id: UUID,
        params: VehicleSearchParams,
        ):
        query = (
            select(BusinessVehicle)
            .join(
                VehicleModels,
                BusinessVehicle.vehicle_id == VehicleModels.id,
            )
            .join(
                VehicleCategory,
                VehicleModels.category_id == VehicleCategory.id,
            )
            .where(
                BusinessVehicle.business_id == business_id,
                BusinessVehicle.status == "available",
            )
            #Fixed Eager Loading: Chain relationships using their model properties
            .options(
                selectinload(BusinessVehicle.vehicle_model)
                .selectinload(VehicleModels.category),
                selectinload(BusinessVehicle.business),
                selectinload(BusinessVehicle.images),
            )
        )

        if params.query:
            search = f"%{params.query.strip()}%"
            query = query.where(
                or_(
                    VehicleModels.make.ilike(search),
                    VehicleModels.model.ilike(search),
                    VehicleCategory.name.ilike(search),
                    BusinessVehicle.description.ilike(search),
                )
            )

        if params.category:
            query = query.where(
                VehicleCategory.name == params.category.lower()
            )

        if params.make:
            query = query.where(VehicleModels.make.ilike(params.make))

        if params.year:
            query = query.where(BusinessVehicle.year == params.year)

        if params.min_price is not None:
            query = query.where(BusinessVehicle.price >= params.min_price)

        if params.max_price is not None:
            query = query.where(BusinessVehicle.price <= params.max_price)

        if params.min_mileage is not None:
            query = query.where(BusinessVehicle.mileage >= params.min_mileage)

        if params.max_mileage is not None:
            query = query.where(BusinessVehicle.mileage <= params.max_mileage)

        if params.fuel_type:
            query = query.where(VehicleModels.fuel_type.ilike(params.fuel_type))

        if params.transmission:
            query = query.where(VehicleModels.transmission.ilike(params.transmission))

        if params.body_type:
            query = query.where(VehicleModels.body_type.ilike(params.body_type))

        offset = (params.page - 1) * params.limit

        query = (
            query
            .order_by(BusinessVehicle.created_at.desc())
            .offset(offset)
            .limit(params.limit)
        )

        result = await self.session.execute(query)

        vehicles = result.scalars().unique().all()

        return  [
            BusinessVehicleResponse(
                id=v.id,
                business_id=v.business_id,
                model=v.vehicle_model.model if v.vehicle_model else "",
                year=v.year,
                type=v.vehicle_model.body_type if v.vehicle_model else None,
                make=v.vehicle_model.make if v.vehicle_model else "",
                price=v.price,
                mileage=v.mileage,
                color=v.color,
                condition=v.condition,
                description=v.description,
                status=v.status,
                images=v.images,
            )
            for v in vehicles
        ]


    async def get_all_vehicles(
            self,
            params: VehicleSearchParams,
        ):
        query = (
            select(BusinessVehicle)
            .join(
                VehicleModels,
                BusinessVehicle.vehicle_id == VehicleModels.id,
            )
            .join(
                VehicleCategory,
                VehicleModels.category_id == VehicleCategory.id,
            )
            .where(
                BusinessVehicle.status == "available",
            )
            # Fixed Eager Loading: Chain relationships using their model properties
            .options(
                selectinload(BusinessVehicle.vehicle_model)
                .selectinload(VehicleModels.category),
                selectinload(BusinessVehicle.business),
                selectinload(BusinessVehicle.images),
            )
        )

        if params.query:
            search = f"%{params.query.strip()}%"
            query = query.where(
                or_(
                    VehicleModels.make.ilike(search),
                    VehicleModels.model.ilike(search),
                    VehicleCategory.name.ilike(search),
                    BusinessVehicle.description.ilike(search),
                )
            )

        if params.category:
            query = query.where(
                VehicleCategory.name == params.category.lower()
            )

        if params.make:
            query = query.where(VehicleModels.make.ilike(params.make))

        if params.year:
            query = query.where(BusinessVehicle.year == params.year)

        if params.min_price is not None:
            query = query.where(BusinessVehicle.price >= params.min_price)

        if params.max_price is not None:
            query = query.where(BusinessVehicle.price <= params.max_price)

        if params.min_mileage is not None:
            query = query.where(BusinessVehicle.mileage >= params.min_mileage)

        if params.max_mileage is not None:
            query = query.where(BusinessVehicle.mileage <= params.max_mileage)

        if params.fuel_type:
            query = query.where(VehicleModels.fuel_type.ilike(params.fuel_type))

        if params.transmission:
            query = query.where(VehicleModels.transmission.ilike(params.transmission))

        if params.body_type:
            query = query.where(VehicleModels.body_type.ilike(params.body_type))

        offset = (params.page - 1) * params.limit

        query = (
            query
            .order_by(BusinessVehicle.created_at.desc())
            .offset(offset)
            .limit(params.limit)
        )

        result = await self.session.execute(query)

        vehicles = result.scalars().unique().all()

        return  [
            BusinessVehicleResponse(
                id=v.id,
                business_id=v.business_id,
                model=v.vehicle_model.model if v.vehicle_model else "",
                year=v.year,
                type=v.vehicle_model.body_type if v.vehicle_model else None,
                make=v.vehicle_model.make if v.vehicle_model else "",
                price=v.price,
                mileage=v.mileage,
                color=v.color,
                condition=v.condition,
                description=v.description,
                status=v.status,
                images=v.images,
            )
            for v in vehicles
        ]
    
    async def commit(self) -> None:
        await self.session.commit()
