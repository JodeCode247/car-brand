from uuid import UUID
from fastapi import HTTPException, status

from app.infrastructure.models.business_member import BusinessMember
from app.domain.repositories.business_repo import BusinessRepository
from app.presentation.schemas.business import BusinessMemberCreate
from app.core.exceptions.exception import DuplicateEmailException,UserNotFoundException
from app.core.security.auth import hash_password, verify_password
from app.core.security.jwt_verify import get_tokens

class BusinessMemberService:

    def __init__(
        self,
        repository: BusinessRepository,
    ):
        self.repository = repository

    async def create_member(self,business_id: UUID,
            data: BusinessMemberCreate,
            ) -> BusinessMember:
            
        member_existing = await self.repository.get_member_by_email(
            business_id=None,
            email=data.email,
        )
        if member_existing:
            raise DuplicateEmailException("Member already exists")
        
        from app.core.security.auth import hash_password

        hashed_password = hash_password(data.password)

        data.password = hashed_password        
        
        member = await self.repository.create_member(business_id=business_id ,data=data)
        
        await self.repository.commit()
        return member
    

    async def login(self,email: str,password: str,) -> dict:
        email = str(email).strip().lower()
        existing_user = await self.repository.get_member_by_email(
            business_id=None,
            email=email,
        )
        if not existing_user:
            raise UserNotFoundException()
        if not verify_password(password,existing_user.password,):
            raise UserNotFoundException()
        
        tokens = await get_tokens({
            "sub":str(existing_user.id),
            "email":existing_user.email,
            "role":existing_user.role         
        })

        tokens["sub"] = existing_user.id        
        return tokens
        