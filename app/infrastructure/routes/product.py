from fastapi import (APIRouter,Depends,File,Form,HTTPException,UploadFile,status,Response,Query)
from app.presentation.schemas.base import ProductResponse, ProductCreate
from app.core.exceptions.exception import ProductNotFoundException
from app.domain.services.product_service import ProductService
from app.infrastructure.factory.product_factory import get_product_service
from app.infrastructure.factory.storage_factory import get_image_service
from app.domain.services.image_service import ImageService
from app.presentation.schemas.base import CategoryResponse,CategoryCreate
from uuid import UUID
from typing import Union,Optional
from pydantic import ValidationError

router = APIRouter(prefix='/products',tags=["Products"])


@router.get("/", response_model=list[ProductResponse])
async def get_products(
    query: Optional[str] = None,
    category: Optional[str] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    in_stock: Optional[bool] = None,
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    service: ProductService = Depends(get_product_service),
):
    
    if min_price is not None and max_price is not None and min_price > max_price:
        raise HTTPException(status_code=422, detail="min_price cannot be greater than max_price")
    
    return await service.get_products(
        query=query,
        category=category,
        min_price=min_price,
        max_price=max_price,
        in_stock=in_stock,
        page=page,
        limit=limit,
    )

@router.post("/", response_model=ProductResponse)
async def create_product(
    data: str = Form(...),
    files:list[UploadFile] = File(...),
    service: ProductService = Depends(get_product_service),
    image_service: ImageService = Depends(get_image_service),
):
    try:
       parsed_data = ProductCreate.model_validate_json(data)
    except ValidationError as e:
       raise HTTPException(status_code=422, detail=e.errors(include_url=False, include_context=False))
    return await service.upload_product(
        data=parsed_data,
        files=files,
        image_service=image_service,
    )

    

@router.get("/{product_id}", response_model=ProductResponse)
async def get_product_by_id(product_id: Union[UUID,str], service:ProductService = Depends(get_product_service)):
    product = await service.get_product_by_id(product_id)
    if product is None:
        raise ProductNotFoundException("Product not found")
    return product


@router.get("category/", response_model=list[CategoryResponse])
async def list_categories(service: ProductService = Depends(get_product_service),):
        return await service.list_categories()


@router.post("category/", response_model=CategoryResponse, status_code=status.HTTP_201_CREATED)
async def create_category(
        data: CategoryCreate,
        service: ProductService = Depends(get_product_service),
        # current_business = Depends(get_current_business),  # protect this route
    ):
        return await service.create_category(data)
