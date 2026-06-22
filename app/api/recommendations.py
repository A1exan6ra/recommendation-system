from fastapi import APIRouter, HTTPException, Query, Depends
from typing import List, Optional
from app.services.recommender import recommender
from app.database import queries as db
from app.api.dependencies import get_current_user
from app.services.recommender import recommender


router = APIRouter(prefix="/recommendations", tags=["Recommendations"])

@router.get("/user/{user_id}")
async def recommend_for_user(
    user_id: int,
    limit: int = Query(10, ge=1, le=50),
    exclude_owned: bool = Query(True, description="Exclude tracks user already has")
):
    user = db.get_user_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail=f"User {user_id} not found")
    
    recommendations = recommender.get_hybrid_recommendations(
        user_id=user_id,
        limit=limit,
        exclude_user_tracks=exclude_owned
    )
    
    return {
        "user_id": user_id,
        "username": user['username'],
        "algorithm": "hybrid",
        "alpha": recommender.alpha,
        "recommendations_count": len(recommendations),
        "recommendations": recommendations
    }

@router.post("/cold-start")
async def recommend_cold_start(
    track_ids: List[str],
    limit: int = Query(10, ge=1, le=50)
):

    if not track_ids:
        raise HTTPException(status_code=400, detail="track_ids cannot be empty")
    
    recommendations = recommender.get_content_based_recommendations(
        track_ids=track_ids,
        limit=limit
    )
    
    return {
        "liked_tracks": track_ids,
        "algorithm": "content-based (cold start)",
        "recommendations_count": len(recommendations),
        "recommendations": recommendations
    }

@router.get("/compare/{user_id}")
async def compare_algorithms(
    user_id: int,
    limit: int = Query(5, ge=1, le=10)
):
    user = db.get_user_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail=f"User {user_id} not found")
    
    comparison = recommender.compare_algorithms(user_id, limit)
    
    return comparison

@router.get("/similar-tracks/{track_id}")
async def get_similar_tracks(
    track_id: str,
    limit: int = Query(10, ge=1, le=20)
):
    track = db.get_track_by_id(track_id)
    if not track:
        raise HTTPException(status_code=404, detail=f"Track {track_id} not found")
    
    similar = recommender.get_content_based_recommendations(
        track_ids=[track_id],
        limit=limit
    )
    
    return {
        "original_track": {
            "track_id": track['track_id'],
            "title": track['title'],
            "artist": track['artist']
        },
        "similar_tracks": similar
    }

@router.get("/stats")
async def get_recommender_stats():
    all_users = db.get_all_users()
    all_tracks = db.get_all_tracks()
    
    return {
        "algorithm_config": {
            "type": "hybrid",
            "alpha": recommender.alpha,
            "collaborative_weight": f"{recommender.alpha * 100:.0f}%",
            "content_weight": f"{(1 - recommender.alpha) * 100:.0f}%"
        },
        "data_stats": {
            "total_users": len(all_users),
            "total_tracks": len(all_tracks)
        },
        "genre_mapping": recommender.genre_map
    }

@router.get("/by-likes")
async def recommend_by_likes(
    limit: int = Query(10, ge=1, le=50),
    current_user = Depends(get_current_user)
):
    from app.services.recommender import recommender
    
    recommendations = recommender.get_recommendations_by_likes(
        user_id=current_user['id'],
        limit=limit
    )
    
    return {
        "user_id": current_user['id'],
        "username": current_user['username'],
        "algorithm": "content-based (likes)",
        "recommendations_count": len(recommendations),
        "recommendations": recommendations
    }
@router.get("/by-genre")
async def recommend_by_genre(
    source: str = Query("playlists", description="playlists, likes, history"),
    limit: int = Query(10, ge=1, le=50),
    current_user = Depends(get_current_user)
):
    
    from app.services.recommender import recommender
    
    # 1. Определяем любимый жанр
    favorite_genre = recommender._get_favorite_genre(
        current_user['id'], 
        source
    )
    
    if not favorite_genre:
        return {
            "user_id": current_user['id'],
            "message": "Недостаточно данных для определения любимого жанра",
            "recommendations": []
        }
    
    # 2. Получаем треки этого жанра
    user_tracks = db.get_user_all_tracks(current_user['id'])
    user_track_ids = [t['track_id'] for t in user_tracks] if user_tracks else []
    
    query = """
        SELECT track_id, title, artist, genre, bpm, energy, total_plays
        FROM tracks
        WHERE genre ILIKE %s
        ORDER BY total_plays DESC
        LIMIT %s
    """
    candidates = db.execute_query(query, (f"%{favorite_genre}%", limit * 2))
    
    # 3. Фильтруем треки, которые уже есть у пользователя
    recommendations = []
    for track in candidates:
        if track['track_id'] in user_track_ids:
            continue
        
        recommendations.append({
            'track_id': track['track_id'],
            'title': track['title'],
            'artist': track['artist'],
            'genre': track.get('genre'),
            'total_plays': track.get('total_plays', 0)
        })
        
        if len(recommendations) >= limit:
            break
    
    return {
        "user_id": current_user['id'],
        "username": current_user['username'],
        "favorite_genre": favorite_genre,
        "source": source,
        "recommendations": recommendations
    }