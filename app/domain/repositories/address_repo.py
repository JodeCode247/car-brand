from typing import Optional
from uuid import UUID
from sqlalchemy import delete, select, update,or_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from app.infrastructure.models import UserAddress
from app.presentation.schemas.orders import AddressBase
from app.domain.interfaces.address_interface import IAddressRepository

class AddressRepository(IAddressRepository):

    def __init__(self,session:AsyncSession):
        self.session = session

    async def create_address(self,user_id:UUID,data:AddressBase) -> Optional[UUID]:
        
        new_address = UserAddress(
            user_id = user_id,
            address_line = data.address_line,
            location=data.location,
            country = data.country
        )
        self.session.add(new_address)
        await self.session.flush()
        return new_address.id

    async def get_address_id_by_details(self,data:AddressBase) -> Optional[UUID]:
        query = select(UserAddress.id).where(
            UserAddress.address_line == data.address_line,
            UserAddress.location == data.location,
            UserAddress.country == data.country
        )
        result = await self.session.execute(query)
        address_id = result.scalar_one_or_none()
        return address_id
    
    async def get_user_address(self,user_id:UUID,address_id:UUID):
        result = await self.session.execute(select(UserAddress)
                                            .where(UserAddress.user_id==user_id,UserAddress.id==address_id
                                                   )
                                                   )
        return result.scalar_one_or_none()    
    
    

