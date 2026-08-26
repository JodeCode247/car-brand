from abc import ABC ,abstractmethod
from app.presentation.schemas.base import ProductResponse,VehicleResponse
from typing import Generic,TypeVar,Any,Union
from pydantic import BaseModel
from uuid import UUID



CreateSchemaT = TypeVar("CreateSchemaT",bound=BaseModel)
ResponseSchemaT = TypeVar("ResponseSchemaT", bound=BaseModel)


class IProductRepository(ABC,Generic[CreateSchemaT]):
    @abstractmethod
    async def get_products(self):
        pass
     
    @abstractmethod
    async def create(self,schema_obj:CreateSchemaT) -> Any:
        """
        Create new record depending on the specific pydantic schema class
        """
        pass
    @abstractmethod
    async def findById(self, identifier: str) -> ResponseSchemaT:
        pass
        
    @abstractmethod
    async def filter_items(self,filters:dict):
        pass
        
    @abstractmethod
    async def filter_items(self, filters: dict):
        pass