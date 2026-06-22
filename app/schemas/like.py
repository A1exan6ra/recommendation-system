from pydantic import BaseModel
from datetime import datetime
from app.schemas.track import TrackResponse

class LikeBase(BaseModel):
    user_id: int
    track_id: str

class LikeResponse(LikeBase):
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

class LikeWithTrack(LikeResponse):
    track: TrackResponse