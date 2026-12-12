from typing import List, Optional,Dict,Any
from uuid import UUID
from sqlalchemy.orm import Session
from sqlalchemy import select, or_ ,and_ ,func,update

from app.infrastructure.models import ProductModels,ProductCategory
from app.presentation.schemas.base import ProductCreate,ProductResponse
from app.domain.interfaces.product_interface import IProductRepository

class ProductRepository():
    def __init__(self, session: Session):
        self.session = session

    async def get_products(
        self,
        query: Optional[str] = None,
        category: Optional[str] = None,
        min_price: Optional[float] = None,
        max_price: Optional[float] = None,
        in_stock: Optional[bool] = None,
        page: int = 1,
        limit: int = 20,
    ):
        stmt = select(ProductModels)
        filters = []

        # If filtering by category name/slug, join the ProductCategory table
        if category:
            stmt = stmt.join(ProductModels.category)
            filters.append(
                or_(
                    ProductCategory.slug == category,
                    ProductCategory.name.ilike(f"%{category}%")
                )
            )

        # Keyword search across title and description
        if query:
            search_term = f"%{query}%"
            filters.append(
                or_(
                    ProductModels.title.ilike(search_term),
                    ProductModels.description.ilike(search_term),
                )
            )

        if min_price is not None:
            filters.append(ProductModels.price >= min_price)

        if max_price is not None:
            filters.append(ProductModels.price <= max_price)

        if in_stock is not None:
            filters.append(ProductModels.in_stock == in_stock)

        if filters:
            stmt = stmt.where(and_(*filters))

        # Pagination & Ordering
        offset = (page - 1) * limit
        stmt = (
            stmt.offset(offset)
            .limit(limit)
            .order_by(ProductModels.created_at.desc())
        )

        result = await self.session.execute(stmt)
        return result.scalars().all()


    async def create(self,schema_obj:ProductCreate) -> ProductResponse:
        db_product = ProductModels(
            title=schema_obj.title,
            price=schema_obj.price,
            images=schema_obj.images,
            quantity=schema_obj.quantity,
            description=schema_obj.description,
            category_id=schema_obj.category,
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
    
    async def get_category_by_slug(self, slug: str) -> ProductCategory | None:
        stmt = select(ProductCategory).where(ProductCategory.slug == slug)
        return (await self.session.execute(stmt)).scalar_one_or_none()

    async def get_category_by_name(self, name: str) -> ProductCategory | None:
        # case-insensitive, so "Phones" and "phones" count as the same name
        stmt = select(ProductCategory).where(func.lower(ProductCategory.name) == name.lower())
        return (await self.session.execute(stmt)).scalar_one_or_none()

    async def list_all(self) -> list[ProductCategory]:
        stmt = select(ProductCategory).order_by(ProductCategory.name.asc())
        return list((await self.session.execute(stmt)).scalars().all())

    async def create_category(self, name: str, slug: str) -> ProductCategory:
        category = ProductCategory(name=name, slug=slug)
        self.session.add(category)
        await self.session.flush()
        return category
    
    async def deduct_stock(self, product_id: UUID, quantity: int) -> bool:
        """
        Takes `quantity` from the product's stock, but only if enough is left.
        Returns True if the stock was taken, False if there wasn't enough.
        The check and the subtraction happen in one statement, so it is safe
        when two payments arrive at the same moment.
        """
        result = await self.session.execute(
            update(ProductModels)
            .where(ProductModels.id == product_id, ProductModels.quantity >= quantity)
            .values(
                quantity=ProductModels.quantity - quantity,
                in_stock=(ProductModels.quantity - quantity) > 0,
            )
        )
        return result.rowcount == 1


    async def restore_stock(self, product_id: UUID, quantity: int) -> None:
        """Puts stock back, for example when an order is cancelled after it was paid."""
        await self.session.execute(
            update(ProductModels)
            .where(ProductModels.id == product_id)
            .values(
                quantity=ProductModels.quantity + quantity,
                in_stock=True,
            )
        )