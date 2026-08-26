from abc import ABC ,abstractmethod
from uuid import UUID
from app.presentation.schemas.orders import AddressBase
from typing import Optional

class IAddressRepository(ABC):

    @abstractmethod
    async def create_address(self,user_id:UUID,data:AddressBase) -> Optional[UUID]:
        pass

    @abstractmethod
    async def get_address_id_by_details(self,data:AddressBase) -> Optional[UUID]:
        pass

    @abstractmethod
    async def get_user_address(self,user_id:UUID,address_id:UUID):
        pass
    