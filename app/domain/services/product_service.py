from typing import Union
from uuid import UUID
from app.presentation.schemas.base import ProductCreate,ProductResponse
from app.core.exceptions.exception import ProductNotFoundException
from app.domain.interfaces.product_interface import IProductRepository
from app.utils.slug import generate_slug

class ProductService:
    def __init__(self,repo:IProductRepository):
        self.repo = repo
        self.session = self.repo.session # Shared session for transactional integrity across repos


    async def get_products(self):
        products = await self.repo.get_products()
        return products

    async def create(self,product:ProductCreate) -> ProductResponse:
        # Generate a slug for the product based on its title
        product.slug = await generate_slug(product.title)
        product = await self.repo.create(product)
        await self.session.commit()
        await self.session.refresh(product)
        return ProductResponse.model_validate(product)
        
    async def get_product_by_id(self,product_id:Union[UUID,str]) -> ProductResponse | None:
        product = await self.repo.findById(product_id)
        if product is None:
            raise ProductNotFoundException()
        return ProductResponse.model_validate(product)
