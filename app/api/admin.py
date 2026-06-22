from fastapi import APIRouter, Depends
from app.api.dependencies import get_current_admin
from app.database import queries as db

router = APIRouter(prefix="/admin", tags=["Admin"])

@router.get("/genre-stats")
async def get_genre_stats(admin = Depends(get_current_admin)):
    
    # Общее количество треков по жанрам
    query = """
        SELECT 
            genre, 
            COUNT(*) as track_count,
            SUM(total_plays) as total_plays,
            AVG(bpm) as avg_bpm,
            AVG(energy) as avg_energy
        FROM tracks
        WHERE genre IS NOT NULL
        GROUP BY genre
        ORDER BY track_count DESC
    """
    genre_stats = db.execute_query(query)
    
    # Популярность жанров среди пользователей
    query = """
        SELECT 
            t.genre,
            COUNT(DISTINCT p.user_id) as user_count,
            COUNT(pt.track_id) as total_additions
        FROM tracks t
        JOIN playlist_tracks pt ON t.track_id = pt.track_id
        JOIN playlists p ON pt.playlist_id = p.id
        WHERE t.genre IS NOT NULL
        GROUP BY t.genre
        ORDER BY user_count DESC
    """
    user_genre_stats = db.execute_query(query)
    
    return {
        "genre_stats": genre_stats,
        "user_genre_preferences": user_genre_stats
    }

@router.get("/user-genre/{user_id}")
async def get_user_genre_analysis(
    user_id: int,
    admin = Depends(get_current_admin)
):
    
    # Проверяем существование пользователя
    user = db.get_user_by_id(user_id)
    if not user:
        return {"error": "User not found"}
    
    # Жанры из плейлистов
    query = """
        SELECT 
            t.genre,
            COUNT(*) as track_count
        FROM tracks t
        JOIN playlist_tracks pt ON t.track_id = pt.track_id
        JOIN playlists p ON pt.playlist_id = p.id
        WHERE p.user_id = %s AND t.genre IS NOT NULL
        GROUP BY t.genre
        ORDER BY track_count DESC
    """
    playlist_genres = db.execute_query(query, (user_id,))
    
    # Жанры из лайков
    query = """
        SELECT 
            t.genre,
            COUNT(*) as like_count
        FROM tracks t
        JOIN likes l ON t.track_id = l.track_id
        WHERE l.user_id = %s AND t.genre IS NOT NULL
        GROUP BY t.genre
        ORDER BY like_count DESC
    """
    like_genres = db.execute_query(query, (user_id,))
    
    # Жанры из истории
    query = """
        SELECT 
            t.genre,
            COUNT(*) as listen_count
        FROM tracks t
        JOIN listening_history lh ON t.track_id = lh.track_id
        WHERE lh.user_id = %s AND t.genre IS NOT NULL
        GROUP BY t.genre
        ORDER BY listen_count DESC
    """
    history_genres = db.execute_query(query, (user_id,))
    
    return {
        "user_id": user_id,
        "username": user['username'],
        "playlist_genres": playlist_genres,
        "like_genres": like_genres,
        "history_genres": history_genres
    }