from typing import List, Optional,Union,Dict,Any
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete, or_, and_ ,func
from sqlalchemy.orm import selectinload


from app.infrastructure.models import VehicleModels,BusinessVehicle,Business
from app.infrastructure.models import VehicleCategory
from app.presentation.schemas.base import ProductResponse,VehicleCreate
from app.presentation.schemas.filters import VehicleSearchParams



class VehicleRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self,schema_obj: VehicleCreate, category_id: UUID) -> ProductResponse:
        db_product = VehicleModels(
            make =schema_obj.make,
            category_id = category_id,
            transmission =schema_obj.transmission,
            description =schema_obj.description,
            model =schema_obj.model,
            fuel_type =schema_obj.fuel_type,
            doors = schema_obj.doors,
            seats = schema_obj.seats,
            slug = schema_obj.slug  # Generate slug from model name
        )
        self.session.add(db_product)
        await self.session.flush()
        return db_product
         

    async def get_vehicles(self):
            result = await self.session.execute(select(VehicleModels))
            vehicles = result.scalars().all()
            return vehicles

    async def find_by_id_or_slug(self, identifier: str):
        try:
            vehicle_id = UUID(identifier)
        except (ValueError, AttributeError):
            vehicle_id = None
        
        if vehicle_id:
            stmt = select(VehicleModels).where(VehicleModels.id == vehicle_id)
        else:
            stmt = select(VehicleModels).where(VehicleModels.slug == identifier)
        
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
    
    
    async def get_category_by_name(self, category_name: str) -> Optional[VehicleCategory]:
        stmt = select(VehicleCategory).where(VehicleCategory.name == category_name)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()


    async def create_category(self, category_name: str, slug: str) -> VehicleCategory:
        new_category = VehicleCategory(name=category_name, slug=slug)
        self.session.add(new_category)
        await self.session.flush()
        return new_category
    
    async def get_categories(self) -> List[VehicleCategory]:
        stmt = select(VehicleCategory)
        result = await self.session.execute(stmt)
        return result.scalars().all()
    
    async def get_vehicle_makes(self) -> List[str]:
        stmt = (
            select(VehicleModels.make)
            .distinct()
            .order_by(VehicleModels.make)
        )

        result = await self.session.execute(stmt)

        return result.scalars().all()


    async def get_vehicle_models(
            self,
            make: str,
        ) -> List[str]:
        stmt = (
            select(VehicleModels.model)
            .where(VehicleModels.make == make)
            .distinct()
            .order_by(VehicleModels.model)
        )

        result = await self.session.execute(stmt)

        return result.scalars().all()
    



    async def search_vehicles(
        self,
        params: VehicleSearchParams,
    ) -> list[BusinessVehicle]:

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
            .join(
                Business,
                BusinessVehicle.business_id == Business.id,
            )
            .where(
                BusinessVehicle.status == "available",
                Business.status == "active",
            )
            .options(
                selectinload(
                    BusinessVehicle.vehicle_model
                ).selectinload(
                    VehicleModels.category
                ),
                selectinload(BusinessVehicle.images),
                selectinload(BusinessVehicle.business),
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
                VehicleCategory.slug == params.category.strip().lower()
            )

        if params.make:
            query = query.where(
                VehicleModels.make.ilike(
                    f"%{params.make.strip()}%"
                )
            )

        if params.model:
            query = query.where(
                VehicleModels.model.ilike(
                    f"%{params.model.strip()}%"
                )
            )

        if params.year:
            query = query.where(
                BusinessVehicle.year == params.year
            )

        if params.min_mileage is not None:
            query = query.where(
                BusinessVehicle.mileage >= params.min_mileage
            )

        if params.max_mileage is not None:
            query = query.where(
                BusinessVehicle.mileage <= params.max_mileage
            )

        if params.min_price is not None:
            query = query.where(
                BusinessVehicle.price >= params.min_price
            )

        if params.max_price is not None:
            query = query.where(
                BusinessVehicle.price <= params.max_price
            )

        if params.fuel_type:
            query = query.where(
                VehicleModels.fuel_type.ilike(
                    f"%{params.fuel_type.strip()}%"
                )
            )

        if params.transmission:
            query = query.where(
                VehicleModels.transmission.ilike(
                    f"%{params.transmission.strip()}%"
                )
            )

        if params.body_type:
            query = query.where(
                VehicleModels.body_type.ilike(
                    f"%{params.body_type.strip()}%"
                )
            )

        offset = (params.page - 1) * params.limit

        query = (
            query
            .order_by(BusinessVehicle.created_at.desc())
            .offset(offset)
            .limit(params.limit)
        )

        result = await self.session.execute(query)

        return result.scalars().unique().all()