from app.domain.interfaces.user_interface import IUserRepository
from app.domain.services.cart_service import CartService
from app.presentation.schemas.users import UserLogin

from app.core.security.auth import verify_password
from app.core.exceptions.exception import UserNotFoundException,AppException,DuplicateEmailException
from app.core.security.jwt_verify import get_tokens
from uuid import UUID
from typing import Optional

class AuthService():
    def __init__(self,user_repo:IUserRepository,cart_service:CartService|None) -> None:
        self.user_repo = user_repo
        self.cart_service = cart_service

    async def login(self,data:UserLogin,guest_cart_id: Optional[UUID]) -> dict:
        existing_user = await self.user_repo.findByEmail(data.email)
        if existing_user is None:
            raise  UserNotFoundException() #THROW ERROR OF EXISTING EMAIL ACCOUNT
        is_valid = verify_password(data.password,existing_user.password)

        if not is_valid:
            raise UserNotFoundException() #THROW ERROR OF EXISTING EMAIL ACCOUNT
        

        merged_cart = None
        if self.cart_service:
            merged_cart = await self.cart_service.merge_cart(
                user_id=existing_user.id,
                guest_cart_id=guest_cart_id
            )


        tokens = await get_tokens({
            "sub":str(existing_user.id),
            "email":existing_user.email,
            "role":existing_user.role            
        })
        tokens["user"] = existing_user
        tokens["cart_id"] = merged_cart.id if merged_cart else None
        return tokens