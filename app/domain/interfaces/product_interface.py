from abc import ABC ,abstractmethod
from pydantic import BaseModel
from uuid import UUID
from typing import Optional





class IProductRepository(ABC):
    @abstractmethod
    async def get_products(self,
        query: Optional[str] = None,
        category_id: Optional[UUID] = None,
        min_price: Optional[float] = None,
        max_price: Optional[float] = None,
        in_stock: Optional[bool] = None,
        page: int = 1,
        limit: int = 20,
    ):
        pass
     
    @abstractmethod
    async def create(self,schema_obj:BaseModel):
        """
        Create new record depending on the specific pydantic schema class
        """
        pass
    @abstractmethod
    async def findById(self, identifier: str) -> BaseModel | None:
        pass
        
    @abstractmethod
    async def filter_items(self,filters:dict):
        pass
        
    @abstractmethod
    async def filter_items(self, filters: dict):
        pass