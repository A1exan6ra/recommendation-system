from fastapi import APIRouter, HTTPException, status
from typing import List
from app.database import queries as db
from app.schemas.playlist import PlaylistCreate, PlaylistResponse
from app.schemas.track import TrackResponse

router = APIRouter(prefix="/playlists", tags=["Playlists"])

@router.get("/", response_model=List[PlaylistResponse])
async def get_all_playlists():
    playlists = db.get_all_playlists()
    
    # Enrich with tracks
    for p in playlists:
        p['tracks'] = db.get_playlist_tracks(p['id'])
    
    return playlists

@router.get("/{playlist_id}", response_model=PlaylistResponse)
async def get_playlist(playlist_id: int):
    playlist = db.get_playlist_by_id(playlist_id)
    if not playlist:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Playlist {playlist_id} not found"
        )
    
    playlist['tracks'] = db.get_playlist_tracks(playlist_id)
    return playlist

@router.get("/user/{user_id}", response_model=List[PlaylistResponse])
async def get_user_playlists(user_id: int):
    user = db.get_user_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    playlists = db.get_playlists_by_user(user_id)
    for p in playlists:
        p['tracks'] = db.get_playlist_tracks(p['id'])
    
    return playlists

@router.post("/", response_model=PlaylistResponse, status_code=status.HTTP_201_CREATED)
async def create_playlist(playlist: PlaylistCreate):
    user = db.get_user_by_id(playlist.user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,  
            detail=f"User {playlist.user_id} not found"
        )
    
    result = db.create_playlist(playlist.model_dump())
    if result is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create playlist"
        )
    return result

@router.post("/{playlist_id}/tracks/{track_id}")
async def add_track_to_playlist(playlist_id: int, track_id: str):
    playlist = db.get_playlist_by_id(playlist_id)
    if not playlist:
        raise HTTPException(status_code=404, detail="Playlist not found")
    
    track = db.get_track_by_id(track_id)
    if not track:
        raise HTTPException(status_code=404, detail="Track not found")
    
    db.add_track_to_playlist(playlist_id, track_id)
    return {"message": f"Track {track_id} added to playlist {playlist_id}"}

@router.delete("/{playlist_id}/tracks/{track_id}")
async def remove_track_from_playlist(playlist_id: int, track_id: str):
    db.remove_track_from_playlist(playlist_id, track_id)
    return {"message": f"Track {track_id} removed from playlist {playlist_id}"}