from pydantic import BaseModel
from datetime import datetime
from typing import List, Optional

class PlaylistBase(BaseModel):
    name: str
    user_id: int

class PlaylistCreate(PlaylistBase):
    pass

class PlaylistResponse(PlaylistBase):
    id: int
    created_at: datetime
    tracks: List['TrackResponse'] = []
    
    class Config:
        from_attributes = True

# Импорт в конце
from app.schemas.track import TrackResponse
PlaylistResponse.model_rebuild()