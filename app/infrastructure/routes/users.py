from fastapi import APIRouter,Depends,Response,Cookie
from uuid import UUID
from app.presentation.schemas.users import UserCreate,UserLogin,UserResponse
from app.infrastructure.factory.user_factory import userFactory
from app.infrastructure.factory.authFactory import authFactory
from app.domain.services.user_service import UserService
from app.domain.services.auth_service import AuthService
from app.utils.dependencies.cart import get_cart_id
from app.infrastructure.middleware.authentication import IsAuthenticated,IsAllowed
from app.core.config import settings
from typing import Optional

router = APIRouter(prefix='/users',tags=["Users"])

IS_PROD = settings.ENVIRONMENT == "production"
site_domain = ".byzaa.shop" if IS_PROD else "localhost"


@router.get('/{user_id}')
async def get_user(
                    user_id:UUID,
                   service:UserService=Depends(userFactory),
                   user: dict=Depends(IsAllowed(["admin"]))
                   ):

    return await service.get_user(user_id)

@router.post('/register',response_model=UserResponse)
async def register(user_shema:UserCreate,service:UserService=Depends(userFactory)):
    return await service.register(user_shema)


@router.post('/login')
async def login(response:Response,user_shema:UserLogin,auth_service:AuthService=Depends(authFactory),guest_cart_id:Optional[UUID] = Depends(get_cart_id)):
    user_data = await auth_service.login(user_shema,guest_cart_id=guest_cart_id)
    response.set_cookie(
            key="access_token",
            value=user_data['access'],
            httponly=True,
            domain=site_domain,
            secure=IS_PROD,
              samesite="none" if IS_PROD else "lax",
              path="/",

        )
    response.set_cookie(
            key="refresh_token",
            value=user_data['refresh'],
            httponly=True,
            domain=site_domain,
            secure=IS_PROD,
           samesite="none" if IS_PROD else "lax"
        )
    cart_id = user_data.get('cart_id')
    if cart_id:
        response.set_cookie(
            key="cart_id",
            value=str(cart_id),
            secure=IS_PROD,
            domain=site_domain,
            httponly=True,   # Protects against XSS attacks
            samesite="none" if IS_PROD else "lax",
            max_age=2592000  # Expires in 30 days (in seconds)
        )
        

    return {
            "message":"Login successful",
            "id":user_data['user'].id
        }


@router.post("/logout")
async def logout(response: Response):
    response.delete_cookie(
        key="cart_id",
        domain=site_domain,
        httponly=True,
        samesite="lax"
    )
    response.delete_cookie(
            key="access_token",
            domain=site_domain,
            httponly=True,
           samesite="lax"
        )
    response.delete_cookie(
            key="refresh_token",
            domain=site_domain,
            httponly=True,
           samesite="lax"
        )
    return {"message": "Logged out successfully and session cleared"}

@router.get('/auth/profile')
async def profile(current_user:dict=Depends(IsAuthenticated),service:UserService=Depends(userFactory),):
    id = current_user['id']
    return await service.get_user(id)
