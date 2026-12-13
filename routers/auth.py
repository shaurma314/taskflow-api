from fastapi import APIRouter, Depends, HTTPException
from schemas.user import UserCreate, UserResponse
from sqlalchemy.ext.asyncio import AsyncSession
from connection import get_db
from models import User
from sqlalchemy import select
from core.security import hash_password, verify_password, create_access_token
from sqlalchemy.exc import IntegrityError
from schemas.user import TokenResponse, UserLogin

router = APIRouter(prefix="/auth", tags=["Authentification"])


@router.post("/register", response_model=UserResponse, status_code=201)
async def register_user(create_user: UserCreate, db: AsyncSession = Depends(get_db)):
    
    result = (await db.execute(select(User).where(User.email == create_user.email))).scalar_one_or_none()
    if result is not None:
        raise HTTPException(status_code=409, detail="Email already registered")
    hashed_pass = hash_password(create_user.password)
    new_user = User(email = create_user.email, hashed_password=hashed_pass, username=create_user.username)
     
    db.add(new_user)
    try:
        await db.commit()
    except IntegrityError:
            await db.rollback()
            result = (await db.execute(select(User).where(User.email == create_user.email))).scalar_one_or_none()
            if result is not None:
                raise HTTPException(status_code=409, detail="Email already registered")
            raise
    await db.refresh(new_user)
    return new_user

@router.post("/login", response_model=TokenResponse, status_code=200)
async def user_login(user_login: UserLogin, db: AsyncSession= Depends(get_db)):

     result = (await db.execute(select(User).where(user_login.email == User.email))).scalar_one_or_none()

     if result is None:
        raise HTTPException(status_code=401, detail="invalid email or password")

     correct_password = verify_password(user_login.password, result.hashed_password)    

     if correct_password == False:
        raise HTTPException(status_code=401, detail="invalid email or password")

     token = create_access_token(result.id)

     return {"access_token": token, "token_type": "bearer"}

     
        

    
