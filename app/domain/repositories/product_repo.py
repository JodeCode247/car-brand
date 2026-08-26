from typing import List, Optional,Union,Dict,Any
from uuid import UUID
from sqlalchemy.orm import Session
from sqlalchemy import select, or_ ,and_

from app.infrastructure.models import ProductModels
from app.presentation.schemas.base import ProductCreate,ProductResponse
from app.domain.interfaces.product_interface import IProductRepository

class ProductRepository(IProductRepository[ProductCreate]):
    def __init__(self, session: Session):
        self.session = session

    async def get_products(self):
         result = await self.session.execute(select(ProductModels))
         products = result.scalars().all()
         return products

    async def create(self,schema_obj:ProductCreate) -> ProductResponse:
        db_product = ProductModels(
            title=schema_obj.title,
            price=schema_obj.price,
            images=schema_obj.images,
            description=schema_obj.description,
            category=schema_obj.category,
            slug=schema_obj.slug,
        )
        self.session.add(db_product)
        await self.session.flush()
        return db_product
         
    async def findById(self,identifier: str):
        try:
            product_id = UUID(identifier)
        except ValueError:
            product_id = None
        if product_id:
            stmt = select(ProductModels).where(
            ProductModels.id == product_id
        )
        else:
            stmt = select(ProductModels).where(
                ProductModels.slug == identifier
            )
        result = await self.session.execute(stmt)
        product = result.scalar_one_or_none()
        return product
    
    async def filter_items(
        self,
        filters: Dict[str, Any],
        limit: int = 20,
        offset: int = 0
    ) -> List[ProductModels]:
        """
        Accepts a dictionary of filters and dynamically applies optimized product queries
        tailored for scalar integer stock levels, pricing, and category structures.
        """
        stmt = select(ProductModels)
        query_conditions = []

        for key, value in filters.items():
            if value is None or value == "":
                continue

            # 1. Fuzzy Text Search on Product Titles
            if key == "title":
                query_conditions.append(ProductModels.title.ilike(f"%{value}%"))

            # 2. Exact Category Matching (Highly optimized via B-Tree index)
            elif key == "category":
                query_conditions.append(ProductModels.category == value)
                
            # 3. Price Boundaries
            elif key == "max_price":
                query_conditions.append(ProductModels.price <= value)
            elif key == "min_price":
                query_conditions.append(ProductModels.price >= value)

            # 4. Inventory Tracking (Filters out out-of-stock items if requested)
            elif key == "in_stock" and value is True:
                query_conditions.append(ProductModels.quantity > 0)
            elif key == "min_quantity":
                query_conditions.append(ProductModels.quantity >= int(value))

            # 5. Minimum Average Rating (e.g., 4 stars and above)
            elif key == "min_rating":
                query_conditions.append(ProductModels.rating >= float(value))
                            
        # Apply unified conditions
        if query_conditions:
            stmt = stmt.where(and_(*query_conditions))
            
        # 🌟 MARKETPLACE OPTIMIZATION: Default to showing the newest arrivals first
        # This leverages the created_at index we built into your ProductModels schema.
        stmt = stmt.order_by(ProductModels.created_at.desc()).limit(limit).offset(offset)
        
        result = await self.session.execute(stmt)
        return list(result.scalars().all())