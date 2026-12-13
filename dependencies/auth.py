from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi import Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from jwt.exceptions import InvalidTokenError

from models import User
from connection import get_db
from core.security import decode_access_token

security = HTTPBearer()


async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security),
                           db: AsyncSession = Depends(get_db)):
    token = credentials.credentials

    try:
        user_id = decode_access_token(token)
    except InvalidTokenError, ValueError:
        raise HTTPException(status_code=401,
    detail="Invalid credentials",
    headers={"WWW-Authenticate": "Bearer"})

    result = (await db.execute(select(User).where(user_id == User.id))).scalar_one_or_none()

    if result is None:
        raise HTTPException(status_code=401,
     detail="Not found",
     headers={"WWW-Authenticate": "Bearer"})

    return result