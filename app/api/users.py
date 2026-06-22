from fastapi import APIRouter, HTTPException, status, Depends
from typing import List
from app.database import queries as db
from app.schemas.user import UserCreate, UserResponse
from app.api.dependencies import get_current_admin


router = APIRouter(prefix="/users", tags=["Users"])

@router.get("/", response_model=List[UserResponse])
async def get_all_users():
    """Get all users"""
    return db.get_all_users()

@router.get("/{user_id}", response_model=UserResponse)
async def get_user(user_id: int):
    """Get user by ID"""
    user = db.get_user_by_id(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User {user_id} not found"
        )
    return user

@router.post("/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(user: UserCreate):
    existing = db.get_user_by_username(user.username)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, 
            detail="Username already exists"
        )
    
    existing_email = db.get_user_by_email(user.email)
    if existing_email:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already exists"
        )
    
    return db.create_user(user.model_dump())


@router.get("/admin/users", response_model=List[UserResponse])
async def admin_get_all_users(admin = Depends(get_current_admin)):
    return db.get_all_users()

@router.delete("/admin/users/{user_id}")
async def admin_delete_user(
    user_id: int,
    admin = Depends(get_current_admin)
):
    user = db.get_user_by_id(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    if user_id == admin['id']:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,  
            detail="Cannot delete yourself"
        )
    
    db.delete_user(user_id)
    return {"message": f"User {user_id} deleted"}