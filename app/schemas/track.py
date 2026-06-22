from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional

class TrackBase(BaseModel):
    track_id: str = Field(..., min_length=1, max_length=50)
    title: str = Field(..., min_length=1, max_length=200)
    artist: str = Field(..., min_length=1, max_length=100)
    genre: Optional[str] = Field(None, max_length=50)
    bpm: Optional[float] = Field(None, ge=0, le=300)
    energy: Optional[float] = Field(None, ge=0, le=1)
    total_plays: int = Field(0, ge=0)

class TrackCreate(TrackBase):
    pass

class TrackResponse(TrackBase):
    id: int
    created_at: datetime
    likes_count: int = 0
    
    class Config:
        from_attributes = True

class TrackPopularity(BaseModel):
    track_id: str
    title: str
    artist: str
    score: int