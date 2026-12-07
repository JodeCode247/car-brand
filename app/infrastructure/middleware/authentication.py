from fastapi import Request,HTTPException,Header
from app.core.security.jwt_verify import verify_token
from uuid import UUID
from app.core.exceptions.exception import TokenErrorException,AuthorizationError
from typing import Callable

from fastapi import Depends

async def get_current_user(request: Request) -> dict: 
    token = request.cookies.get("access_token")

    if token is None:
        raise TokenErrorException()

    if token.startswith("Bearer "):
        token = token.replace("Bearer ", "")

    payload = await verify_token(token)

    user_id_or_business_id = payload.get("sub")
    role = payload.get("role")
    email = payload.get('email')

    if not user_id_or_business_id:
        raise TokenErrorException()
    
    if not role:
        raise TokenErrorException()
        
    if user_id_or_business_id is not None:
        try:
            id = UUID(user_id_or_business_id)
        except Exception:
            raise TokenErrorException()
    
    return {
        "id": id,
        "role": role,
        'email':email,
         }

def IsAuthenticated(current_user: dict=Depends(get_current_user)) -> dict:
    return current_user

def IsAllowed(roles: list[str]) -> Callable:

    async def check_role(
        request: Request
    ):
        current_user = await get_current_user(request)
        user_role = current_user.get("role")

        if user_role not in roles:
            raise AuthorizationError()

        return current_user
    return check_role



async def get_token_from_header(authorization: str = Header(None)):
    if not authorization:
        raise TokenErrorException(401, "Missing token")

    try:
        scheme, token = authorization.split()
        if scheme.lower() != "bearer":
            raise TokenErrorException("Invalid auth scheme")
        return token
    except ValueError:
        raise HTTPException(401, "Invalid token format")
