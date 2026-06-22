from fastapi import APIRouter, HTTPException, status, Query
from typing import List, Optional
from app.database import queries as db
from app.schemas.track import TrackCreate, TrackResponse, TrackPopularity

router = APIRouter(prefix="/tracks", tags=["Tracks"])
@router.get("/")
async def get_all_tracks(
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0)
):
    tracks = db.get_all_tracks(limit, offset)
    total = db.get_tracks_count()
    
    return {
        "data": tracks,
        "pagination": {
            "limit": limit,
            "offset": offset,
            "total": total,
            "has_more": offset + limit < total
        }
    }

@router.get("/search")
async def search_tracks(q: str, limit: int = 20):
    if not q or len(q.strip()) < 2:
        return {"results": [], "message": "Query too short (min 2 chars)"}
    
    results = db.search_tracks(q.strip(), limit)
    return {
        "query": q,
        "results_count": len(results),
        "results": results
    }

@router.get("/popular", response_model=List[TrackPopularity])
async def get_popular_tracks(limit: int = 10):
    tracks = db.get_popular_tracks(limit)
    return tracks

@router.post("/", response_model=TrackResponse, status_code=status.HTTP_201_CREATED)
async def create_track(track: TrackCreate):
    existing = db.get_track_by_id(track.track_id)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,  
            detail=f"Track {track.track_id} already exists"
        )
    return db.create_track(track.model_dump())


@router.get("/{track_id}", response_model=TrackResponse)
async def get_track(track_id: str):
    track = db.get_track_by_id(track_id)
    if not track:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Track {track_id} not found"
        )
    return track

@router.post("/{track_id}/play")
async def play_track(track_id: str):
    track = db.get_track_by_id(track_id)
    if not track:
        raise HTTPException(status_code=404, detail="Track not found")
    
    db.update_track_plays(track_id)
    return {"message": f"Track {track_id} played", "success": True}