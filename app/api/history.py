from fastapi import APIRouter, Depends, HTTPException, Query
from app.database import queries as db
from app.api.dependencies import get_current_user
from app.schemas.history import (
    ListeningHistoryResponse,
    ListeningHistoryWithTrack,
    ListeningStats
)
from typing import List, Optional

router = APIRouter(prefix="/history", tags=["History"])

@router.post("/listen/{track_id}")
async def listen_track(
    track_id: str,
    duration: Optional[int] = Query(None, description="Длительность прослушивания в секундах"),
    skipped: bool = Query(False, description="Был ли трек пропущен"),
    current_user = Depends(get_current_user)
):
    # Проверяем, существует ли трек
    track = db.get_track_by_id(track_id)
    if not track:
        raise HTTPException(status_code=404, detail="Track not found")
    
    # Добавляем запись в историю
    result = db.add_listening(
        user_id=current_user['id'],
        track_id=track_id,
        duration=duration,
        skipped=skipped
    )
    
    # Увеличиваем счётчик прослушиваний в треке
    db.update_track_plays(track_id)
    
    return {
        "message": f"Track {track_id} played",
        "success": True,
        "listening_id": result['id'] if result else None
    }

@router.get("/me", response_model=List[dict])
async def get_my_history(
    limit: int = Query(50, ge=1, le=100),
    current_user = Depends(get_current_user)
):
    history = db.get_user_history(current_user['id'], limit)
    return history

@router.get("/me/recent")
async def get_recently_played(
    limit: int = Query(20, ge=1, le=50),
    current_user = Depends(get_current_user)
):
    track_ids = db.get_recently_played_track_ids(current_user['id'], limit)
    return {"recently_played": track_ids}

@router.get("/me/top", response_model=List[dict])
async def get_top_played_tracks(
    limit: int = Query(10, ge=1, le=50),
    current_user = Depends(get_current_user)
):
    top_tracks = db.get_most_played_tracks(current_user['id'], limit)
    return top_tracks

@router.get("/me/stats", response_model=dict)
async def get_my_stats(
    current_user = Depends(get_current_user)
):
    stats = db.get_user_listening_stats(current_user['id'])
    if not stats:
        return {
            "total_plays": 0,
            "unique_tracks": 0,
            "skipped_count": 0,
            "avg_duration": None
        }
    return stats

@router.get("/track/{track_id}/listens")
async def get_track_listen_count(track_id: str):
    track = db.get_track_by_id(track_id)
    if not track:
        raise HTTPException(status_code=404, detail="Track not found")
    
    count = db.get_track_total_listens(track_id)
    return {"track_id": track_id, "total_listens": count}