import psycopg2
from app.utils.config import config

def create_database():
    try:
        conn = psycopg2.connect(
            host=config.DB_HOST,
            port=config.DB_PORT,
            user=config.DB_USER,
            password=config.DB_PASSWORD,
            database="postgres"
        )
        conn.autocommit = True
        cur = conn.cursor()
        
        cur.execute("SELECT 1 FROM pg_database WHERE datname = %s", (config.DB_NAME,))
        exists = cur.fetchone()
        
        if not exists:
            cur.execute(f"CREATE DATABASE {config.DB_NAME}")
            print(f"✅ Database '{config.DB_NAME}' created")
        else:
            print(f"✅ Database '{config.DB_NAME}' already exists")
        
        cur.close()
        conn.close()
    except Exception as e:
        print(f"❌ Error: {e}")

def insert_test_data():
    conn = psycopg2.connect(
        host=config.DB_HOST,
        port=config.DB_PORT,
        database=config.DB_NAME,
        user=config.DB_USER,
        password=config.DB_PASSWORD
    )
    cur = conn.cursor()
    
    tracks = [
        ('TR001', 'Bohemian Rhapsody', 'Queen', 'Rock', 72.5, 0.85, 10000),
        ('TR002', 'Billie Jean', 'Michael Jackson', 'Pop', 117.0, 0.90, 9500),
        ('TR003', 'Stairway to Heaven', 'Led Zeppelin', 'Rock', 63.0, 0.75, 8000),
        ('TR004', 'Smells Like Teen Spirit', 'Nirvana', 'Rock', 117.0, 0.95, 8500),
        ('TR005', 'Bad Guy', 'Billie Eilish', 'Pop', 135.0, 0.70, 7000),
        ('TR006', 'Blinding Lights', 'The Weeknd', 'Pop', 171.0, 0.85, 12000),
        ('TR007', 'Levitating', 'Dua Lipa', 'Pop', 103.0, 0.90, 6500),
        ('TR008', 'Shape of You', 'Ed Sheeran', 'Pop', 96.0, 0.80, 15000),
        ('TR009', 'Hotel California', 'Eagles', 'Rock', 75.0, 0.70, 6000),
        ('TR010', 'Take Five', 'Dave Brubeck', 'Jazz', 170.0, 0.60, 3000),
    ]
    
    for track in tracks:
        cur.execute("""
            INSERT INTO tracks (track_id, title, artist, genre, bpm, energy, total_plays)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (track_id) DO NOTHING
        """, track)


    users = [
        ('rock_lover', 'rock@example.com'),
        ('pop_fan', 'pop@example.com'),
        ('jazz_listener', 'jazz@example.com'),
    ]
    
    for user in users:
        cur.execute("""
            INSERT INTO users (username, email)
            VALUES (%s, %s)
            ON CONFLICT (username) DO NOTHING
            RETURNING id
        """, user)
        result = cur.fetchone()
        if result:
            user_id = result[0]
            
            if user[0] == 'rock_lover':
                cur.execute("INSERT INTO playlists (user_id, name) VALUES (%s, %s) RETURNING id", (user_id, 'Rock Classics'))
                playlist_id = cur.fetchone()[0]
                rock_tracks = ['TR001', 'TR003', 'TR004', 'TR009']
                for track_id in rock_tracks:
                    cur.execute("INSERT INTO playlist_tracks (playlist_id, track_id) VALUES (%s, %s) ON CONFLICT DO NOTHING", (playlist_id, track_id))
            
            elif user[0] == 'pop_fan':
                cur.execute("INSERT INTO playlists (user_id, name) VALUES (%s, %s) RETURNING id", (user_id, 'Pop Hits'))
                playlist_id = cur.fetchone()[0]
                pop_tracks = ['TR002', 'TR005', 'TR006', 'TR007', 'TR008']
                for track_id in pop_tracks:
                    cur.execute("INSERT INTO playlist_tracks (playlist_id, track_id) VALUES (%s, %s) ON CONFLICT DO NOTHING", (playlist_id, track_id))
            
            elif user[0] == 'jazz_listener':
                cur.execute("INSERT INTO playlists (user_id, name) VALUES (%s, %s) RETURNING id", (user_id, 'Jazz Favorites'))
                playlist_id = cur.fetchone()[0]
                cur.execute("INSERT INTO playlist_tracks (playlist_id, track_id) VALUES (%s, %s) ON CONFLICT DO NOTHING", (playlist_id, 'TR010'))
    
    conn.commit()
    cur.close()
    conn.close()
    print("✅ Test data inserted")

if __name__ == "__main__":
    print("📦 Setting up database...")
    create_database()
    
    print("📊 Creating tables...")
    from app.database.models import init_db
    init_db()
    
    print("🎵 Inserting test data...")
    insert_test_data()
    
    print("✅ Database setup complete!")
    print("\n🚀 You can now run: python main.py")