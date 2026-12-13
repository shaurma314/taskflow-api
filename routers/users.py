from schemas import UserResponse
from fastapi import Depends, APIRouter
from connection import get_db
from models.user import User
from dependencies.auth import get_current_user

get_router = APIRouter(prefix="/users", tags=["Users"])

@get_router.get("/me", response_model=UserResponse, status_code=200)
async def get_user(current_user: User = Depends(get_current_user)):
    return current_user
