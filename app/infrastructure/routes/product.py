from fastapi import APIRouter, Depends,UploadFile,File
from app.presentation.schemas.base import ProductResponse, ProductCreate
from app.core.exceptions.exception import ProductNotFoundException
from app.domain.services.product_service import ProductService
from app.infrastructure.factory.product_factory import get_product_service
from app.infrastructure.factory.storage_factory import get_image_service
from app.domain.services.image_service import ImageService
from uuid import UUID
from typing import Union,Annotated
from pydantic import WithJsonSchema

# 1. Define a safe type alias that tricks Swagger into showing the file picker
SwaggerImage = Annotated[
    UploadFile, 
    WithJsonSchema({"type": "string", "format": "binary"})
]
router = APIRouter(prefix="/products", tags=["Products"])


@router.get("/", response_model=list[ProductResponse])
async def get_products(service:ProductService = Depends(get_product_service)):
    return await service.get_products()

@router.post("/", response_model=ProductResponse)
async def create_product(
    product: ProductCreate = Depends(ProductCreate.as_form),
    service: ProductService = Depends(get_product_service),
    image_service: ImageService = Depends(get_image_service),
    images: list[SwaggerImage] = File(...),
):
    image_urls = []

    if images:
        image_urls = await image_service.upload_images(
            images,
            folder="products"
        )

    product.images = image_urls

    return await service.create(product)

@router.get("/{product_id}", response_model=ProductResponse)
async def get_product_by_id(product_id: Union[UUID,str], service:ProductService = Depends(get_product_service)):
    product = await service.get_product_by_id(product_id)
    if product is None:
        raise ProductNotFoundException("Product not found")
    return product
