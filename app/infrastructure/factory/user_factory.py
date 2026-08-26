from fastapi import Depends
from sqlalchemy.orm import Session

from app.domain.repositories.users_repo import UserRepository
from app.domain.services.user_service import UserService
from app.database import get_db

async def userFactory(session:Session =Depends(get_db)):
    user_repo = UserRepository(session)
    user_service = UserService(user_repo)
    return user_service

