from sqlalchemy.orm import Session
from sqlalchemy import select,update
from uuid import UUID

from app.domain.interfaces.user_interface import IUserRepository
from app.infrastructure.models.users import Users, UserAddress
from app.presentation.schemas.users import UserCreate


class UserRepository(IUserRepository):
    def __init__(self,session:Session) -> None:
        self.session = session
    
    async def findByEmail(self,email)-> Users:
        result = await self.session.execute(select(Users).where(Users.email==email))
        user = result.scalar_one_or_none()
        return user

    async def findById(self,id:UUID)-> Users:
        result = await self.session.execute(select(Users).where(Users.id==id))
        user = result.scalar_one_or_none()
        return user

    async def getAll(self)-> list[Users]:
        result = await self.session.execute(select(Users))
        return result.all()

    async def create(self,data:UserCreate)-> Users:
        db_user = Users(
            email=data.email,
            first_name=data.first_name,
            last_name=data.last_name,
            password = data.password,
            gender = data.gender,
            phone_number = data.phone_number,
            image = data.image,
            date_of_birth = data.date_of_birth,)
        
        if data.address:
            address = UserAddress(
                address_line=data.address.address_line,
                location=data.address.location,
                country=data.address.country,
            )

            db_user.addresses.append(address)  
        
        self.session.add(db_user)

        await self.session.flush()
        await self.session.refresh(db_user)
        return db_user
    
    async def update(self, id: UUID, data: dict):
        stmt = update(Users).where(Users.id == id).values(**data).returning(Users)
        result = await self.session.execute(stmt)
        existing = result.scalar_one_or_none()
        if not existing:
            return None
        await self.session.flush()

        db_user = result.scalar_one_or_none()
        if db_user:
            return db_user
        return None


