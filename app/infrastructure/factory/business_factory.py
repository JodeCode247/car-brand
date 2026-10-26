from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.repositories.business_repo import BusinessRepository
from app.domain.services.business_member_service import BusinessMemberService
from app.domain.services.business_service import BusinessService
from app.domain.repositories.vehicle_repo import VehicleRepository

from app.database import get_db


def business_factory(
    session: AsyncSession = Depends(get_db),
) -> BusinessService:

    repository = BusinessRepository(session)
    vehicle_repository = VehicleRepository(session)

    return BusinessService(
        repository=repository,
        session=session,
        vehicle_repository=vehicle_repository
    )


def business_member_factory(
    session: AsyncSession = Depends(get_db),
) -> BusinessMemberService:

    repository = BusinessRepository(session)

    return BusinessMemberService(
        repository=repository,
    )