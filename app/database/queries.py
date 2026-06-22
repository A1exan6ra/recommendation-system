from app.database.session import execute_query
from typing import Optional, List, Dict, Any
import psycopg2

# TRACKS

def get_all_tracks():
    query = "SELECT * FROM tracks ORDER BY id"
    return execute_query(query)

def get_track_by_id(track_id: str):
    query = "SELECT * FROM tracks WHERE track_id = %s"
    result = execute_query(query, (track_id,))
    return result[0] if result else None

def create_track(track_data: dict):
    query = """
        INSERT INTO tracks (track_id, title, artist, genre, bpm, energy, total_plays)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        RETURNING id, track_id, title, artist, genre, bpm, energy, total_plays, created_at
    """
    params = (
        track_data['track_id'],
        track_data['title'],
        track_data['artist'],
        track_data.get('genre'),
        track_data.get('bpm'),
        track_data.get('energy'),
        track_data.get('total_plays', 0)
    )
    result = execute_query(query, params)
    
    if result and len(result) > 0:
        return result[0]
    return get_track_by_id(track_data['track_id'])

def get_popular_tracks(limit: int = 10):
    query = """
        SELECT track_id, title, artist, total_plays as score
        FROM tracks
        ORDER BY total_plays DESC
        LIMIT %s
    """
    return execute_query(query, (limit,))

def update_track_plays(track_id: str):
    query = "UPDATE tracks SET total_plays = total_plays + 1 WHERE track_id = %s"
    return execute_query(query, (track_id,), fetch=False)

def search_tracks(query: str, limit: int = 20):
    sql = """
        SELECT * FROM tracks 
        WHERE title ILIKE %s OR artist ILIKE %s
        ORDER BY total_plays DESC
        LIMIT %s
    """
    params = (f"%{query}%", f"%{query}%", limit)
    return execute_query(sql, params)

# USERS

def get_user_by_email(email: str):
    query = "SELECT id, username, email, hashed_password, created_at FROM users WHERE email = %s"
    result = execute_query(query, (email,))
    return result[0] if result else None

def get_all_users():
    query = "SELECT id, username, email, is_admin, created_at FROM users ORDER BY id"
    return execute_query(query)

def get_user_by_id(user_id: int):
    query = "SELECT id, username, email, is_admin, created_at FROM users WHERE id = %s"
    result = execute_query(query, (user_id,))
    return result[0] if result else None

def get_user_by_username(username: str):
    query = "SELECT id, username, email, hashed_password, is_admin, created_at FROM users WHERE username = %s"
    result = execute_query(query, (username,))
    return result[0] if result else None

def create_user(user_data: dict):
    query = """
        INSERT INTO users (username, email, hashed_password, is_admin)
        VALUES (%s, %s, %s, %s)
        RETURNING id, username, email, is_admin, created_at
    """
    params = (
        user_data['username'],
        user_data['email'],
        user_data['hashed_password'],
        user_data.get('is_admin', False)
    )
    result = execute_query(query, params)
    return result[0] if result else None

def delete_user(user_id: int):
    query = "DELETE FROM users WHERE id = %s RETURNING id"
    result = execute_query(query, (user_id,))
    return result[0] if result else None

# PLAYLISTS

def get_all_playlists():
    query = "SELECT id, user_id, name, created_at FROM playlists ORDER BY id"
    return execute_query(query)

def get_playlist_by_id(playlist_id: int):
    query = "SELECT id, user_id, name, created_at FROM playlists WHERE id = %s"
    result = execute_query(query, (playlist_id,))
    return result[0] if result else None

def get_playlists_by_user(user_id: int):
    query = "SELECT id, user_id, name, created_at FROM playlists WHERE user_id = %s"
    return execute_query(query, (user_id,))

def create_playlist(playlist_data: dict):
    query = """
        INSERT INTO playlists (user_id, name)
        VALUES (%s, %s)
        RETURNING id, user_id, name, created_at
    """
    result = execute_query(query, (playlist_data['user_id'], playlist_data['name']))
    
    if result and len(result) > 0:
        return dict(result[0])
    return None

def get_playlist_tracks(playlist_id: int):
    query = """
        SELECT t.* 
        FROM tracks t
        JOIN playlist_tracks pt ON t.track_id = pt.track_id
        WHERE pt.playlist_id = %s
    """
    return execute_query(query, (playlist_id,))

def add_track_to_playlist(playlist_id: int, track_id: str):
    query = """
        INSERT INTO playlist_tracks (playlist_id, track_id)
        VALUES (%s, %s)
        ON CONFLICT (playlist_id, track_id) DO NOTHING
    """
    return execute_query(query, (playlist_id, track_id), fetch=False)

def remove_track_from_playlist(playlist_id: int, track_id: str):
    query = "DELETE FROM playlist_tracks WHERE playlist_id = %s AND track_id = %s"
    return execute_query(query, (playlist_id, track_id), fetch=False)

def get_user_all_tracks(user_id: int):
    query = """
        SELECT DISTINCT t.*
        FROM tracks t
        JOIN playlist_tracks pt ON t.track_id = pt.track_id
        JOIN playlists p ON pt.playlist_id = p.id
        WHERE p.user_id = %s
    """
    return execute_query(query, (user_id,))

def get_all_tracks(limit: int = 20, offset: int = 0):
    query = """
        SELECT * FROM tracks 
        ORDER BY id 
        LIMIT %s OFFSET %s
    """
    return execute_query(query, (limit, offset))

def get_tracks_count():
    query = "SELECT COUNT(*) as total FROM tracks"
    result = execute_query(query)
    return result[0]['total'] if result else 0

# ============ LIKES ============

def get_like(user_id: int, track_id: str):
    query = "SELECT * FROM likes WHERE user_id = %s AND track_id = %s"
    result = execute_query(query, (user_id, track_id))
    return result[0] if result else None

def add_like(user_id: int, track_id: str):
    query = """
        INSERT INTO likes (user_id, track_id)
        VALUES (%s, %s)
        ON CONFLICT (user_id, track_id) DO NOTHING
        RETURNING *
    """
    result = execute_query(query, (user_id, track_id))
    return result[0] if result else None

def remove_like(user_id: int, track_id: str):
    query = "DELETE FROM likes WHERE user_id = %s AND track_id = %s RETURNING *"
    result = execute_query(query, (user_id, track_id))
    return result[0] if result else None

def get_user_likes(user_id: int):
    query = """
        SELECT t.*, l.created_at as liked_at
        FROM likes l
        JOIN tracks t ON l.track_id = t.track_id
        WHERE l.user_id = %s
        ORDER BY l.created_at DESC
    """
    return execute_query(query, (user_id,))

def get_liked_track_ids(user_id: int):
    query = "SELECT track_id FROM likes WHERE user_id = %s"
    results = execute_query(query, (user_id,))
    return [r['track_id'] for r in results] if results else []

def get_track_like_count(track_id: str):
    query = "SELECT COUNT(*) as like_count FROM likes WHERE track_id = %s"
    result = execute_query(query, (track_id,))
    return result[0]['like_count'] if result else 0

# ============ LISTENING HISTORY ============

def add_listening(user_id: int, track_id: str, duration: int = None, skipped: bool = False):
    query = """
        INSERT INTO listening_history (user_id, track_id, duration_played, is_skipped)
        VALUES (%s, %s, %s, %s)
        RETURNING id, user_id, track_id, played_at, duration_played, is_skipped
    """
    result = execute_query(query, (user_id, track_id, duration, skipped))
    return result[0] if result else None

def get_user_history(user_id: int, limit: int = 50):
    query = """
        SELECT 
            lh.id, lh.played_at, lh.duration_played, lh.is_skipped,
            t.track_id, t.title, t.artist, t.genre, t.bpm, t.energy
        FROM listening_history lh
        JOIN tracks t ON lh.track_id = t.track_id
        WHERE lh.user_id = %s
        ORDER BY lh.played_at DESC
        LIMIT %s
    """
    return execute_query(query, (user_id, limit))

def get_recently_played_track_ids(user_id: int, limit: int = 20):
    query = """
        SELECT DISTINCT track_id
        FROM listening_history
        WHERE user_id = %s
        ORDER BY played_at DESC
        LIMIT %s
    """
    results = execute_query(query, (user_id, limit))
    return [r['track_id'] for r in results] if results else []

def get_most_played_tracks(user_id: int, limit: int = 10):
    query = """
        SELECT 
            t.track_id, t.title, t.artist, t.genre,
            COUNT(lh.id) as play_count
        FROM listening_history lh
        JOIN tracks t ON lh.track_id = t.track_id
        WHERE lh.user_id = %s
        GROUP BY t.track_id, t.title, t.artist, t.genre
        ORDER BY play_count DESC
        LIMIT %s
    """
    return execute_query(query, (user_id, limit))

def get_track_total_listens(track_id: str):
    query = "SELECT COUNT(*) as total_listens FROM listening_history WHERE track_id = %s"
    result = execute_query(query, (track_id,))
    return result[0]['total_listens'] if result else 0

def get_user_listening_stats(user_id: int):
    query = """
        SELECT 
            COUNT(*) as total_plays,
            COUNT(DISTINCT track_id) as unique_tracks,
            SUM(CASE WHEN is_skipped = TRUE THEN 1 ELSE 0 END) as skipped_count,
            AVG(duration_played) as avg_duration
        FROM listening_history
        WHERE user_id = %s
    """
    result = execute_query(query, (user_id,))
    return result[0] if result else {}