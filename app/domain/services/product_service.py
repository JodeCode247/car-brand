from typing import Union,Optional
from uuid import UUID
from app.presentation.schemas.base import ProductCreate,ProductResponse,CategoryCreate,CategoryResponse
from app.core.exceptions.exception import (ProductNotFoundException,AppException)
from app.domain.repositories.product_repo import ProductRepository
from app.utils.slug import generate_slug
import logging
from sqlalchemy.exc import IntegrityError

logger = logging.getLogger(__name__)

class ProductService:
    def __init__(self,repo:ProductRepository):
        self.repo = repo
        self.session = self.repo.session # Shared session for transactional integrity across repos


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
        return await self.repo.get_products(
            query=query,
            category=category,
            min_price=min_price,
            max_price=max_price,
            in_stock=in_stock,
            page=page,
            limit=limit,
        )
    
    from app.domain.services.image_service import ImageService

    async def upload_product(self,data:ProductCreate,files,image_service:ImageService) -> ProductResponse:

        category_exist = await self.repo.get_category_by_name(data.category)
        if not category_exist:
            raise ProductNotFoundException(f"Category {data.category} does not exist ")
        if not files:
            raise AppException("At least one product image is required")

        try:
            image_results_list = await image_service.upload_images(files=files, folder=f"products-{data.category}")
            print("Image results:", image_results_list)  # Debugging line to check the image results


            
            image_urls = [image["url"] for image in image_results_list]
            print (image_urls)

            # Generate a slug for the product based on its title
            generated_slug =generate_slug(data.title,extend=True)

            product_data = data.model_copy(update={
                "images": image_urls,
                "slug": generated_slug,
                "category":category_exist.id
            })

            product = await self.repo.create(product_data)
            await self.session.commit()
            await self.session.refresh(product)

            return product
            
        except Exception as e:
            await self.session.rollback()
                  
            await image_service.delete_images(uploaded=image_results_list) 

            logger.exception("Failed to create product")                    

            raise AppException(f"Failed to create product with images") from e
        
        
    async def get_product_by_id(self,product_id:Union[UUID,str]) -> ProductResponse | None:
        product = await self.repo.findById(product_id)
        if product is None:
            raise ProductNotFoundException()
        return ProductResponse.model_validate(product)
    

    async def create_category(self, data: CategoryCreate) -> CategoryResponse:
        slug = data.slug or generate_slug(data.name)
        if not slug:
            raise AppException("Could not make a URL name from that category name")

        if await self.repo.get_by_name(data.name):
            raise AppException(f"A category named '{data.name}' already exists")
        if await self.repo.get_by_slug(slug):
            raise AppException(f"The slug '{slug}' is already used by another category")

        try:
            category = await self.repo.create_category(name=data.name, slug=slug)
            await self.session.commit()
        except IntegrityError:
            # two people creating the same category at the same moment
            await self.session.rollback()
            raise AppException("That category already exists")

        await self.session.refresh(category)
        return CategoryResponse.model_validate(category)

    async def list_categories(self) -> list[CategoryResponse]:
        categories = await self.repo.list_all()
        return [CategoryResponse.model_validate(c) for c in categories]
