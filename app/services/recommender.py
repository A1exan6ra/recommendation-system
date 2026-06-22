import numpy as np
from typing import List, Dict, Any, Optional
from app.database.session import execute_query
from app.database.queries import get_user_all_tracks, get_all_tracks
from app.utils.config import config
from app.database import queries as db
from app.database.queries import (
    get_user_all_tracks,
    get_all_tracks,
    get_track_by_id,
    execute_query
)

class HybridRecommender:
    
    def __init__(self, alpha: float = None):
        self.alpha = alpha if alpha is not None else config.ALPHA
        
        self.genre_map = {
            'Rock': 0.9, 'Metal': 0.85, 'Punk': 0.85,
            'Pop': 0.8, 'Dance': 0.75, 'Electronic': 0.7,
            'Hip Hop': 0.65, 'Rap': 0.65, 'R&B': 0.6,
            'Jazz': 0.4, 'Blues': 0.35, 'Classical': 0.2,
            'Country': 0.3, 'Folk': 0.25, 'Indie': 0.5,
            'Alternative': 0.55, 'Unknown': 0.5
        }
    
    def _encode_genre(self, genre: Optional[str]) -> float:
        if not genre:
            return 0.5
        return self.genre_map.get(genre, 0.5)
    
    def _normalize_bpm(self, bpm: Optional[float]) -> float:
        if not bpm or bpm <= 0:
            return 0.5
        bpm = float(bpm)
        return min(max(bpm / 140.0, 0), 1)
    
    def _track_to_vector(self, track: Dict[str, Any]) -> np.ndarray:
        bpm_value = track.get('bpm')
        if bpm_value is not None:
            bpm_value = float(bpm_value)
        
        energy_value = track.get('energy', 0.5)
        if energy_value is not None:
            energy_value = float(energy_value)
        
        return np.array([
            self._encode_genre(track.get('genre')),
            self._normalize_bpm(bpm_value),
            energy_value
    ])
    
    def _cosine_similarity(self, vec_a: np.ndarray, vec_b: np.ndarray) -> float:
        dot_product = np.dot(vec_a, vec_b)
        norm_a = np.linalg.norm(vec_a)
        norm_b = np.linalg.norm(vec_b)
        
        if norm_a == 0 or norm_b == 0:
            return 0
        
        return float(dot_product / (norm_a * norm_b))
    
    def get_user_tracks(self, user_id: int) -> List[Dict[str, Any]]:
        return get_user_all_tracks(user_id)
    
    def find_similar_users(self, user_id: int, top_n: int = 5) -> List[Dict[str, Any]]:
        user_tracks = self.get_user_tracks(user_id)
        user_track_ids = [t['track_id'] for t in user_tracks]
        
        if not user_track_ids:
            return []
        
        query = """
            SELECT 
                p.user_id,
                COUNT(DISTINCT pt.track_id) as common_tracks,
                u.username
            FROM playlist_tracks pt
            JOIN playlists p ON pt.playlist_id = p.id
            JOIN users u ON p.user_id = u.id
            WHERE pt.track_id = ANY(%s)
                AND p.user_id != %s
            GROUP BY p.user_id, u.username
            ORDER BY common_tracks DESC
            LIMIT %s
        """
        return execute_query(query, (user_track_ids, user_id, top_n))
    
    def get_collaborative_candidates(self, similar_users: List[Dict], limit: int = 30) -> List[Dict]:
        if not similar_users:
            return []
        
        user_ids = [u['user_id'] for u in similar_users]
        
        query = """
            SELECT 
                t.track_id,
                t.title,
                t.artist,
                t.genre,
                t.bpm,
                t.energy,
                COUNT(*) as popularity
            FROM tracks t
            JOIN playlist_tracks pt ON t.track_id = pt.track_id
            JOIN playlists p ON pt.playlist_id = p.id
            WHERE p.user_id = ANY(%s)
            GROUP BY t.track_id, t.title, t.artist, t.genre, t.bpm, t.energy
            ORDER BY popularity DESC
            LIMIT %s
        """
        return execute_query(query, (user_ids, limit))
    
    def get_user_profile_vector(self, user_id: int) -> np.ndarray:
        user_tracks = self.get_user_tracks(user_id)
        
        if not user_tracks:
            return np.array([0.5, 0.5, 0.5])
        
        vectors = [self._track_to_vector(t) for t in user_tracks]
        return np.mean(vectors, axis=0)
    
    def calculate_content_score(self, track: Dict, user_vector: np.ndarray) -> float:
        track_vector = self._track_to_vector(track)
        return self._cosine_similarity(track_vector, user_vector)
    
    def get_hybrid_recommendations(
        self, 
        user_id: int, 
        limit: int = None,
        exclude_user_tracks: bool = True
    ) -> List[Dict[str, Any]]:
        if limit is None:
            limit = config.TOP_N
        
        user_tracks = self.get_user_tracks(user_id)
        user_track_ids = {t['track_id'] for t in user_tracks}
        
        similar_users = self.find_similar_users(user_id)
        
        candidates = self.get_collaborative_candidates(similar_users, limit=50)
        
        if not candidates:
            # Fallback to content-based only
            all_tracks = get_all_tracks()
            candidates = all_tracks
        
        user_vector = self.get_user_profile_vector(user_id)
        
        recommendations = []
        
        for track in candidates:
            track_id = track['track_id']
            
            if exclude_user_tracks and track_id in user_track_ids:
                continue
            
            collab_score = min(track.get('popularity', 0) / 20.0, 1.0) if 'popularity' in track else 0.5
            
            content_score = self.calculate_content_score(track, user_vector)
            
            hybrid_score = self.alpha * collab_score + (1 - self.alpha) * content_score
            
            recommendations.append({
                'track_id': track['track_id'],
                'title': track['title'],
                'artist': track['artist'],
                'genre': track.get('genre'),
                'bpm': track.get('bpm'),
                'energy': track.get('energy'),
                'collaborative_score': round(collab_score, 4),
                'content_score': round(content_score, 4),
                'hybrid_score': round(hybrid_score, 4)
            })
        
        recommendations.sort(key=lambda x: x['hybrid_score'], reverse=True)
        
        return recommendations[:limit]
    
    def get_content_based_recommendations(
        self, 
        track_ids: List[str], 
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        if not track_ids:
            # Return most popular tracks
            query = """
                SELECT track_id, title, artist, genre, bpm, energy, total_plays
                FROM tracks
                ORDER BY total_plays DESC
                LIMIT %s
            """
            return execute_query(query, (limit,))
        
        query = """
            SELECT * FROM tracks WHERE track_id = ANY(%s)
        """
        liked_tracks = execute_query(query, (track_ids,))
        
        if not liked_tracks:
            return []
        
        vectors = [self._track_to_vector(t) for t in liked_tracks]
        avg_vector = np.mean(vectors, axis=0)
        
        all_tracks = get_all_tracks()
        
        recommendations = []
        for track in all_tracks:
            if track['track_id'] in track_ids:
                continue
            
            track_vector = self._track_to_vector(track)
            similarity = self._cosine_similarity(track_vector, avg_vector)
            
            recommendations.append({
                'track_id': track['track_id'],
                'title': track['title'],
                'artist': track['artist'],
                'genre': track.get('genre'),
                'similarity_score': round(similarity, 4)
            })
        
        recommendations.sort(key=lambda x: x['similarity_score'], reverse=True)
        return recommendations[:limit]
    
    def compare_algorithms(self, user_id: int, limit: int = 5) -> Dict[str, Any]:
        user_tracks = self.get_user_tracks(user_id)
        
        similar_users = self.find_similar_users(user_id)
        collab_recs = self.get_collaborative_candidates(similar_users, limit)
        
        user_vector = self.get_user_profile_vector(user_id)
        all_tracks = get_all_tracks()
        user_track_ids = {t['track_id'] for t in user_tracks}
        
        content_recs = []
        for track in all_tracks:
            if track['track_id'] in user_track_ids:
                continue
            score = self.calculate_content_score(track, user_vector)
            content_recs.append({**track, 'content_score': score})
        content_recs.sort(key=lambda x: x['content_score'], reverse=True)
        content_recs = content_recs[:limit]
        
        hybrid_recs = self.get_hybrid_recommendations(user_id, limit)
        
        return {
            'user_id': user_id,
            'user_tracks_count': len(user_tracks),
            'collaborative_recommendations': collab_recs,
            'content_based_recommendations': content_recs,
            'hybrid_recommendations': hybrid_recs,
            'algorithm_config': {
                'alpha': self.alpha,
                'description': f"{self.alpha*100:.0f}% collaborative, {(1-self.alpha)*100:.0f}% content-based"
            }
        }


    def get_recommendations_by_likes(self, user_id: int, limit: int = 10) -> list:
        from app.database import queries as db
        import numpy as np
        
        liked_ids = db.get_liked_track_ids(user_id)
        
        if not liked_ids:
            return []
        
        placeholders = ','.join(['%s'] * len(liked_ids))
        query = f"""
            SELECT genre, bpm, energy FROM tracks 
            WHERE track_id IN ({placeholders})
        """
        liked_tracks = db.execute_query(query, tuple(liked_ids))
        
        if not liked_tracks:
            return []
        
        avg_genre = sum([self._encode_genre(t['genre']) for t in liked_tracks]) / len(liked_tracks)
        avg_bpm = sum([self._normalize_bpm(t['bpm']) for t in liked_tracks if t['bpm']]) / len(liked_tracks)
        avg_energy = sum([t['energy'] for t in liked_tracks if t['energy']]) / len(liked_tracks)
        
        user_vector = np.array([avg_genre, avg_bpm, avg_energy])
        
        all_tracks = db.get_all_tracks()
        
        recommendations = []
        for track in all_tracks:
            if track['track_id'] in liked_ids:
                continue
            
            track_vector = self._track_to_vector(track)
            similarity = self._cosine_similarity(track_vector, user_vector)
            
            recommendations.append({
                'track_id': track['track_id'],
                'title': track['title'],
                'artist': track['artist'],
                'genre': track.get('genre'),
                'similarity_score': round(similarity, 4)
            })
        
        recommendations.sort(key=lambda x: x['similarity_score'], reverse=True)
        return recommendations[:limit]
    
    def get_genre_recommendations(self, user_id: int, limit: int = 10, source: str = "playlists") -> list:
       
        from app.database import queries as db
        import numpy as np
        
        favorite_genre = self._get_favorite_genre(user_id, source)
        
        if not favorite_genre:
            return []
        
        user_tracks = db.get_user_all_tracks(user_id)
        user_track_ids = [t['track_id'] for t in user_tracks] if user_tracks else []
        
        query = """
            SELECT track_id, title, artist, genre, bpm, energy, total_plays
            FROM tracks
            WHERE genre ILIKE %s
            ORDER BY total_plays DESC
            LIMIT %s
        """
        candidates = db.execute_query(query, (f"%{favorite_genre}%", limit * 2))
        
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
        
        return recommendations
    
    def get_favorite_genre(self, user_id: int, source: str = "playlists") -> str:
        from app.database import queries as db
        
        if source == "playlists":
            # Анализ жанров из плейлистов
            user_tracks = db.get_user_all_tracks(user_id)
            if not user_tracks:
                return None
            
            genres = {}
            for track in user_tracks:
                genre = track.get('genre')
                if genre:
                    genres[genre] = genres.get(genre, 0) + 1
            
            if not genres:
                return None
            
            return max(genres, key=genres.get)
        
        elif source == "likes":
            liked_track_ids = db.get_liked_track_ids(user_id)
            if not liked_track_ids:
                return None
            
            placeholders = ','.join(['%s'] * len(liked_track_ids))
            query = f"SELECT genre FROM tracks WHERE track_id IN ({placeholders})"
            liked_tracks = db.execute_query(query, tuple(liked_track_ids))
            
            genres = {}
            for track in liked_tracks:
                genre = track.get('genre')
                if genre:
                    genres[genre] = genres.get(genre, 0) + 1
            
            if not genres:
                return None
            
            return max(genres, key=genres.get)
        
        elif source == "history":
            history = db.get_user_history(user_id, limit=100)
            if not history:
                return None
            
            genres = {}
            for entry in history:
                genre = entry.get('genre')
                if genre:
                    genres[genre] = genres.get(genre, 0) + 1
            
            if not genres:
                return None
            
            return max(genres, key=genres.get)
        return None
    
recommender = HybridRecommender()