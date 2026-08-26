# from fastapi import Depends
# from fastapi.security import OAuth2PasswordBearer
# import jwt
# from sqlalchemy.ext.asyncio import AsyncSession
# from app.core.config import settings
# from app.core.exceptions import AuthenticationError, NotFoundError
# from app.database.session import get_db
# from app.database.models import User
# from app.repositories.user_repository import UserRepository

# oauth2_scheme = OAuth2PasswordBearer(tokenUrl=f"{settings.API_V1_STR}/auth/login")

# async def get_current_user(
#     db: AsyncSession = Depends(get_db), 
#     token: str = Depends(oauth2_scheme)
# ) -> User:
#     try:
#         payload = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
#         user_id: str = payload.get("sub")
#         if user_id is None:
#             raise AuthenticationError()
#     except jwt.PyJWTError:
#         raise AuthenticationError()
        
#     repo = UserRepository(db)
#     user = await repo.get_by_id(user_id)
#     if not user:
#         raise NotFoundError("User not found context tracking")
#     return user