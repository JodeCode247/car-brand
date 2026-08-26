from fastapi import HTTPException
from app.core.config import settings
import jwt
from datetime import datetime,timedelta,UTC
from app.core.exceptions.exception import TokenErrorException

ALGORITHM = "HS256"


async def get_tokens(data:dict)->dict:
    try:
        access_payload = data.copy()
        refresh_payload = data.copy()

        access_payload.update({
            "exp": datetime.now(UTC) + timedelta(
                minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
            ),
            "type": "acc"
        })

        refresh_payload.update({
            "exp": datetime.now(UTC) + timedelta(
                minutes=settings.REFRESH_TOKEN_EXPIRE_MINUTES
            ),
            "type": "ref"
        })

        access = jwt.encode(
            access_payload,
            settings.SECRET,
            algorithm=ALGORITHM
        )

        refresh = jwt.encode(
            refresh_payload,
            settings.SECRET,
            algorithm=ALGORITHM
        )

        if not access or not refresh:
            raise TokenErrorException()

        return {
            "access":access,
            "refresh":refresh
        }
    except Exception:
        raise TokenErrorException()



async def verify_token(token:str) ->dict:
    try:
        payload = jwt.decode(
            token,
            settings.SECRET,
            algorithms=[ALGORITHM]
        )
        
        if payload.get("type") != "acc":
            raise HTTPException(status_code=401, detail="Invalid token type")
        print("PAYLOAD:",payload)
        return payload

    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")
