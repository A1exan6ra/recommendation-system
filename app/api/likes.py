from fastapi import APIRouter, Depends, HTTPException, status
from app.database import queries as db
from app.schemas.like import LikeResponse, LikeWithTrack
from app.api.dependencies import get_current_user
from typing import List

router = APIRouter(prefix="/likes", tags=["Likes"])

@router.post("/{track_id}")
async def add_like(
    track_id: str,
    current_user = Depends(get_current_user)
):
    # Проверяем, существует ли трек
    track = db.get_track_by_id(track_id)
    if not track:
        raise HTTPException(status_code=404, detail="Track not found")
    
    # Проверяем, не стоит ли уже лайк
    existing = db.get_like(current_user['id'], track_id)
    if existing:
        return {"message": f"Track {track_id} already liked"}
    
    # Добавляем лайк
    result = db.add_like(current_user['id'], track_id)
    if result:
        return {"message": f"Track {track_id} liked", "success": True}
    return {"message": "Failed to like track", "success": False}

@router.delete("/{track_id}")
async def remove_like(
    track_id: str,
    current_user = Depends(get_current_user)
):
    # Проверяем, существует ли трек
    track = db.get_track_by_id(track_id)
    if not track:
        raise HTTPException(status_code=404, detail="Track not found")
    
    # Проверяем, есть ли лайк
    existing = db.get_like(current_user['id'], track_id)
    if not existing:
        return {"message": f"Track {track_id} not liked"}
    
    # Удаляем лайк
    result = db.remove_like(current_user['id'], track_id)
    if result:
        return {"message": f"Track {track_id} unliked", "success": True}
    return {"message": "Failed to unlike track", "success": False}

@router.get("/me", response_model=List[dict])
async def get_my_likes(
    current_user = Depends(get_current_user)
):
    likes = db.get_user_likes(current_user['id'])
    return likes

@router.get("/track/{track_id}")
async def get_track_like_count(track_id: str):
    # Проверяем, существует ли трек
    track = db.get_track_by_id(track_id)
    if not track:
        raise HTTPException(status_code=404, detail="Track not found")
    
    count = db.get_track_like_count(track_id)
    return {"track_id": track_id, "like_count": count}

@router.get("/me/ids")
async def get_my_liked_ids(
    current_user = Depends(get_current_user)
):
    ids = db.get_liked_track_ids(current_user['id'])
    return {"liked_track_ids": ids}