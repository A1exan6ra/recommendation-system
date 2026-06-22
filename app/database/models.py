from datetime import datetime

class Track:
    table_name = "tracks"
    
    @staticmethod
    def create_table():
        query = """
        CREATE TABLE IF NOT EXISTS tracks (
            id SERIAL PRIMARY KEY,
            track_id VARCHAR(50) UNIQUE NOT NULL,
            title VARCHAR(200) NOT NULL,
            artist VARCHAR(100) NOT NULL,
            genre VARCHAR(50),
            bpm DECIMAL(5,2),
            energy DECIMAL(3,2),
            total_plays INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
        from app.database.session import execute_query
        execute_query(query, fetch=False)

class User:
    @staticmethod
    def create_table():
        query = """
        CREATE TABLE IF NOT EXISTS users (
            id SERIAL PRIMARY KEY,
            username VARCHAR(50) UNIQUE NOT NULL,
            email VARCHAR(100) UNIQUE NOT NULL,
            hashed_password VARCHAR(255) NOT NULL,
            is_admin BOOLEAN DEFAULT FALSE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
        from app.database.session import execute_query
        execute_query(query, fetch=False)

    @staticmethod
    def add_password_column():
        query = """
        DO $$ 
        BEGIN 
            IF NOT EXISTS (SELECT 1 FROM information_schema.columns 
                           WHERE table_name='users' AND column_name='hashed_password') THEN
                ALTER TABLE users ADD COLUMN hashed_password VARCHAR(255) NOT NULL DEFAULT '';
            END IF;
        END $$;
        """
        from app.database.session import execute_query
        execute_query(query, fetch=False)

class Playlist:
    table_name = "playlists"
    
    @staticmethod
    def create_table():
        query = """
        CREATE TABLE IF NOT EXISTS playlists (
            id SERIAL PRIMARY KEY,
            user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
            name VARCHAR(100) NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
        from app.database.session import execute_query
        execute_query(query, fetch=False)

class PlaylistTrack:
    table_name = "playlist_tracks"
    
    @staticmethod
    def create_table():
        query = """
        CREATE TABLE IF NOT EXISTS playlist_tracks (
            playlist_id INTEGER REFERENCES playlists(id) ON DELETE CASCADE,
            track_id VARCHAR(50) REFERENCES tracks(track_id) ON DELETE CASCADE,
            added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY (playlist_id, track_id)
        )
        """
        from app.database.session import execute_query
        execute_query(query, fetch=False)

class Like:
    table_name = "likes"
    
    @staticmethod
    def create_table():
        query = """
        CREATE TABLE IF NOT EXISTS likes (
            id SERIAL PRIMARY KEY,
            user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
            track_id VARCHAR(50) REFERENCES tracks(track_id) ON DELETE CASCADE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(user_id, track_id)
        )
        """
        from app.database.session import execute_query
        execute_query(query, fetch=False)

class ListeningHistory:
    table_name = "listening_history"
    
    @staticmethod
    def create_table():
        query = """
        CREATE TABLE IF NOT EXISTS listening_history (
            id SERIAL PRIMARY KEY,
            user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
            track_id VARCHAR(50) REFERENCES tracks(track_id) ON DELETE CASCADE,
            played_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            duration_played INTEGER,
            is_skipped BOOLEAN DEFAULT FALSE
        )
        """
        from app.database.session import execute_query
        execute_query(query, fetch=False)

def init_db():
    Track.create_table()
    User.create_table()
    Playlist.create_table()
    PlaylistTrack.create_table()
    Like.create_table()
    ListeningHistory.create_table()
    print("Database tables created ✅")