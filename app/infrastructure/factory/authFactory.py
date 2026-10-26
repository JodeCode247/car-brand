from fastapi import Depends
from app.domain.repositories.users_repo import UserRepository
from app.domain.services.auth_service import AuthService
from app.infrastructure.factory.cart_factory import CartFactory
from app.database import get_db

def authFactory(session=Depends(get_db)):
    user_repo = UserRepository(session)
    auth_service = AuthService(user_repo,CartFactory(session=session))

    return auth_service
