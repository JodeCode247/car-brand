from typing import List, Optional,Union,Dict,Any
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete, or_, and_ ,func

from app.infrastructure.models import VehicleModels
from app.presentation.schemas.base import ProductResponse,VehicleCreate
from app.domain.interfaces.product_interface import IProductRepository


class VehicleRepository(IProductRepository[VehicleCreate]):
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self,schema_obj: VehicleCreate ) -> ProductResponse:
        db_product = VehicleModels(
            make =schema_obj.make,
            price =schema_obj.price,
            year=schema_obj.year,
            engine =schema_obj.engine,
            transmission =schema_obj.transmission,
            images =schema_obj.images,
            description =schema_obj.description,
            model =schema_obj.model,
            mileage =schema_obj.mileage,
            colors =schema_obj.colors,
            fuel_type =schema_obj.fuel_type,
            location =schema_obj.location,
            in_stock =schema_obj.in_stock,
            features =schema_obj.features,
            condition =schema_obj.condition,
            slug =schema_obj.slug,
        )
        self.session.add(db_product)
        await self.session.flush()
        return db_product
         

    async def get_products(self):
            result = await self.session.execute(select(VehicleModels))
            products = result.scalars().all()
            return products

    async def findById(self,identifier: str):
        try:
            vehicle_id = UUID(identifier)
        except ValueError:
            vehicle_id = None
        
        if vehicle_id:
            stmt = select(VehicleModels).where(
            VehicleModels.id == vehicle_id
        )
        else:
            stmt = select(VehicleModels).where(
                VehicleModels.slug == identifier
            )
        
        result = await self.session.execute(stmt)
        product = result.scalar_one_or_none()
        return product
    
    
    async def filter_items(
        self,
        filters: Dict[str, Any],
        limit: int = 20,
        offset: int = 0
    ) -> List[VehicleModels]:
        """
        Accepts a dictionary of filters and dynamically applies the query
        optimized for performance types (integers, ranges, and native arrays).
        """
        stmt = select(VehicleModels)
        query_conditions = []

        for key, value in filters.items():
            if value is None or value == "":
                continue

            # 1. Text Search Filters (Fast via GIN Trigram indexes)
            if key in ["make", "model", "engine", "fuel_type", "condition", "location"]:
                column = getattr(VehicleModels, key)
                query_conditions.append(column.ilike(f"%{value}%"))
                
            # 2. Price Boundaries
            elif key == "max_price":
                query_conditions.append(VehicleModels.price <= value)
            elif key == "min_price":
                query_conditions.append(VehicleModels.price >= value)

            # 3. Mileage Boundaries (Now integer-safe!)
            elif key == "max_mileage":
                query_conditions.append(VehicleModels.mileage <= int(value))
            elif key == "min_mileage":
                query_conditions.append(VehicleModels.mileage >= int(value))

            # 4. Year Boundaries
            elif key == "max_year":
                query_conditions.append(VehicleModels.year <= int(value))
            elif key == "min_year":
                query_conditions.append(VehicleModels.year >= int(value))

            # 5. Native Array Lookups (Matches elements within your ARRAY(String) setups)
            elif key in ["colors", "features"]:
                column = getattr(VehicleModels, key)
                # Looks for any row containing this single string element inside its database array
                query_conditions.append(column.contains([value]))

            # 6. Boolean Flags
            elif key == "in_stock":
                query_conditions.append(VehicleModels.in_stock == bool(value))
            elif key == "free_shipping":
                query_conditions.append(VehicleModels.free_shipping == bool(value))
                            
        # Apply conditions to the main execution blueprint
        if query_conditions:
            stmt = stmt.where(and_(*query_conditions))
            
        # Standardize output order (keeps pagination stable on your Next.js front-end)
        stmt = stmt.order_by(VehicleModels.id).limit(limit).offset(offset)
        
        result = await self.session.execute(stmt)
        return list(result.scalars().all())