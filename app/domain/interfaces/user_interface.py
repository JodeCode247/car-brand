from sqlalchemy.orm import Session
from abc import ABC, abstractmethod
from uuid import UUID
from app.infrastructure.models.users import Users
from app.presentation.schemas.users import UserBase


class IUserRepository(ABC):
    def __init__(self,session:Session) -> None:
        self.session =session
    

    @abstractmethod
    async def findByEmail(self,email)-> Users:
        pass

    @abstractmethod
    async def findById(self,id:UUID)-> Users:
        pass
    
    @abstractmethod
    async def getAll(self)-> list[Users]:
        pass

    @abstractmethod
    async def create(self,data:UserBase)-> Users:
        pass
    
    @abstractmethod
    async def update(self, id: UUID, data: dict)-> Users:
        pass
