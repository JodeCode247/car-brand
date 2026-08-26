from sqlalchemy.orm import Session
from uuid import UUID
from fastapi import Response
from app.domain.interfaces.user_interface import IUserRepository
from app.presentation.schemas.users import UserCreate,UserLogin
from app.core.security.auth import verify_password,hash_password
from app.core.exceptions.exception import UserNotFoundException,AppException,DuplicateEmailException

class UserService():
    def __init__(self, repo:IUserRepository):
        self.repository = repo
        self.session = self.repository.session

    
    async def register(self,data:UserCreate):
        existing = await self.repository.findByEmail(data.email)
        if existing:
            raise DuplicateEmailException() #THROW ERROR OF EXISTING EMAIL ACCOUNT
        hashed_password = hash_password(data.password)
        data.password = hashed_password
        
        user = await self.repository.create(data)
        await self.session.commit()
        return user
    
    async def login(self,data:UserLogin):
        user = await self.repository.findByEmail(data.email)
        if not user:
            raise UserNotFoundException()
        if not verify_password(data.password,user.password):
            raise AppException("Invalid credentials")
        return user

    async def get_user(self,id:UUID):
        user = await self.repository.findById(id)
        if not user:
            raise UserNotFoundException()
        return user