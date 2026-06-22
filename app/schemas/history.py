from pydantic import BaseModel
from datetime import datetime
from typing import Optional
from app.schemas.track import TrackResponse

class ListeningHistoryBase(BaseModel):
    user_id: int
    track_id: str
    duration_played: Optional[int] = None
    is_skipped: bool = False

class ListeningHistoryCreate(ListeningHistoryBase):
    pass

class ListeningHistoryResponse(ListeningHistoryBase):
    id: int
    played_at: datetime
    
    class Config:
        from_attributes = True

class ListeningHistoryWithTrack(ListeningHistoryResponse):
    track: TrackResponse

class ListeningStats(BaseModel):
    total_plays: int
    unique_tracks: int
    skipped_count: int
    avg_duration: Optional[float] = None