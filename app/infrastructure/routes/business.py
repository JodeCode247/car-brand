from typing import Optional,List
from uuid import UUID
import json
from fastapi import (APIRouter,Depends,File,Form,HTTPException,UploadFile,status,Response,)

from app.presentation.schemas.business import (BusinessLogin,BusinessMemberCreate,BusinessMemberResponse,BusinessRegister,
                                               BusinessResponse,
                                            BusinessVehicleCreate,BusinessVehicleResponse,
)
from app.presentation.schemas.filters import VehicleSearchParams
from app.domain.services.business_member_service import ( BusinessMemberService,)
from app.domain.services.business_service import BusinessService
from app.infrastructure.factory.business_factory import (business_factory, business_member_factory,)
from app.infrastructure.middleware.authentication import IsAuthenticated,IsAllowed
from app.infrastructure.factory.storage_factory import get_image_service
from app.domain.services.image_service import ImageService
from app.core.config import settings


router = APIRouter(prefix="/business",tags=["Businesses"],)

IS_PROD = settings.ENVIRONMENT == "production"

@router.post("/auth/register",response_model=BusinessResponse,status_code=status.HTTP_201_CREATED,)
async def register_business(
    data: BusinessRegister,
    service: BusinessService = Depends(business_factory),
):
    return await service.register(data)

@router.get('/auth/profile',response_model=BusinessResponse)
async def profile(service:BusinessService=Depends(business_factory),current_user:dict=Depends(IsAuthenticated),):
    id = current_user['id']
    print("Current user ID:", id)  # Debugging line to check the value of id
    business = await service.get_business(id)
    return business

@router.post("/member/auth/login",)
async def login_business_member(
    data: BusinessLogin,
    response:Response,
    service: BusinessMemberService = Depends(business_member_factory),
):
    token = await service.login(
        email=str(data.email),
        password=data.password,
    )

    response.set_cookie(
            key="access_token",
            value=token['access'],
            httponly=True,
            secure=IS_PROD,
            samesite="none" if IS_PROD else "lax",
            path="/",
        )
    response.set_cookie(
            key="refresh_token",
            value=token['refresh'],
            httponly=True,
            secure=IS_PROD,
           samesite="none" if IS_PROD else "lax"
        )

    return  {
            "message":"Login successful",
            "id":token['sub']
        }

@router.post("/auth/login")
async def login_business(
    data: BusinessLogin,
    response:Response,
    service: BusinessService = Depends(business_factory),
):
    token = await service.login(
        email=str(data.email),
        password=data.password,
    )

    response.set_cookie(
            key="access_token",
            value=token['access'],
            httponly=True,
            secure=IS_PROD,  # Local development only; use True with HTTPS.
            samesite="none" if IS_PROD else "lax",
            path="/",
            )
    response.set_cookie(
            key="refresh_token",
            value=token['refresh'],
            httponly=True,
            secure=IS_PROD,
           samesite="none" if IS_PROD else "lax",
           path="/"
        )

    return  {
            "message":"Login successful",
            "id":token['sub']
        }


@router.post("/members",response_model=BusinessMemberResponse,status_code=status.HTTP_201_CREATED,)
async def create_business_member(data: BusinessMemberCreate,
    permission=Depends(IsAllowed(["business_admin"])),
    business: dict = Depends(IsAuthenticated),
    service: BusinessMemberService = Depends(
        business_member_factory
    ),
):
    return await service.create_member(
        business_id=business["id"],
        data=data,
    )



# @router.get("/{business_slug}")
# async def get_business_by_slug(
#     business_slug: str,
#     permission=Depends(IsAllowed(["business_admin",'sales',"user"])),
#     service: BusinessService = Depends(business_factory),
# ):
#     return await service.get_business_by_slug(
#         business_slug=business_slug,
#     )
@router.get("/vehicles", response_model=list[BusinessVehicleResponse])
async def get_business_vehicles(
    permission=Depends(IsAllowed(["business_admin"])),
    business: dict = Depends(IsAuthenticated),
    service: BusinessService = Depends(business_factory),
):
    vehicles = await service.get_business_vehicles(business_id=business["id"])
    
    return [
        BusinessVehicleResponse(
            id=v.id,
            business_id=v.business_id,
            model=v.vehicle_model.model if v.vehicle_model else "",
            year=v.year,
            type=v.vehicle_model.body_type if v.vehicle_model else None,  # Mapping type to body_type (or fuel_type)
            make=v.vehicle_model.make if v.vehicle_model else "",
            price=v.price,
            mileage=v.mileage,
            color=v.color,
            condition=v.condition,
            description=v.description,
            status=v.status,
        )
        for v in vehicles
    ]


@router.post("/vehicles",response_model=BusinessVehicleResponse,status_code=status.HTTP_201_CREATED,)
async def create_vehicle(
    data: str = Form(...),  # Receive as string from FormData
    files: list[UploadFile] = File(...),
    permission=Depends(IsAllowed(["business_admin"])),
    business: dict = Depends(IsAuthenticated),
    service: BusinessService = Depends(business_factory),
    image_service: ImageService = Depends(get_image_service),
):
    
    parsed_data = BusinessVehicleCreate(**json.loads(data))
    return await service.create_vehicle_with_images(
        business_id=business["id"],
        data=parsed_data,
        files=files,
        image_service=image_service,
    )



@router.put("/vehicles/{vehicle_id}/images",status_code=status.HTTP_201_CREATED,)
async def upload_vehicle_image(
    vehicle_id: UUID,
    files: List[UploadFile] = File(...),
    permission=Depends(IsAllowed(["business_admin"])),
    business: dict = Depends(IsAuthenticated),
    service: BusinessService = Depends(business_factory),
    image_service: ImageService = Depends(get_image_service),
):
    business_id=business["id"]
    try:
        image_results_list = (
            await image_service.upload_images(
                files=files,
                folder="business_vehicles",
            )
        )

        vehicle_images = await service.upload_vehicle_image(
            business_id=business_id,
            vehicle_id=vehicle_id,
            image_results_list=image_results_list,
        )

        return vehicle_images

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to upload vehicle images: {str(exc)}"
        )


@router.delete("/vehicles/images/{image_id}",status_code=status.HTTP_204_NO_CONTENT,)
async def delete_vehicle_image(
    image_id: UUID,
    permission=Depends(IsAllowed(["business_admin"])),
    business: dict = Depends(IsAuthenticated),
    service: BusinessService = Depends(business_factory),
):
    business_id=business["id"]
    await service.delete_vehicle_image(
        business_id=business_id,
        image_id=image_id,
    )

    return None


@router.get("/sales")
async def get_business_sales(
    permission=Depends(IsAllowed(["business_admin",'sales',"user"])),
   business: dict = Depends(IsAuthenticated),
    service: BusinessService = Depends(business_factory),
):
    business_id=business["id"]
    return await service.get_sales(
        business_id=business_id
    )



@router.get("/{business_slug}/vehicles",response_model=List[BusinessVehicleResponse],status_code=status.HTTP_200_OK,)
async def search_vehicles(
    business_slug: str,
    query: Optional[str] = None,
    category: Optional[str] = None,
    make: Optional[str] = None,
    year: Optional[int] = None,
    min_mileage: Optional[int] = None,
    max_mileage: Optional[int] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    fuel_type: Optional[str] = None,
    transmission: Optional[str] = None,
    body_type: Optional[str] = None,
    page: int = 1,
    limit: int = 20,
    service: BusinessService = Depends(business_factory),
):
    params = VehicleSearchParams(
        query=query,
        category=category,
        make=make,
        year=year,
        min_mileage=min_mileage,
        max_mileage=max_mileage,
        min_price=min_price,
        max_price=max_price,
        fuel_type=fuel_type,
        transmission=transmission,
        body_type=body_type,
        page=page,
        limit=limit,
    )

    return await service.filter_business_vehicle(business_slug=business_slug,params=params)




@router.get("/vehicles/all/",response_model=list[BusinessVehicleResponse],)
async def get_vehicles(
    query: Optional[str] = None,
    category: Optional[str] = None,
    model: Optional[str] = None,
    make: Optional[str] = None,
    year: Optional[int] = None,
    min_mileage: Optional[int] = None,
    max_mileage: Optional[int] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    fuel_type: Optional[str] = None,
    transmission: Optional[str] = None,
    body_type: Optional[str] = None,
    page: int = 1,
    limit: int = 20,
    service: BusinessService = Depends(business_factory),
        ):
        params = VehicleSearchParams(
        query=query,
        category=category,
        model=model,
        make=make,
        year=year,
        min_mileage=min_mileage,
        max_mileage=max_mileage,
        min_price=min_price,
        max_price=max_price,
        fuel_type=fuel_type,
        transmission=transmission,
        body_type=body_type,
        page=page,
        limit=limit,
    )
        
        return await service.get_vehicles(params=params)
    





