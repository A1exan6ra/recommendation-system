import random
import psycopg2
from app.utils.config import config

# ============================================================
# НАСТРОЙКИ
# ============================================================

USERS_COUNT = 20
TRACKS_COUNT = 100
PLAYLISTS_COUNT = 50
MAX_TRACKS_IN_PLAYLIST = 20

# Жанры и их BPM-диапазоны
GENRES = ['Rock', 'Pop', 'Electronic', 'Jazz', 'Classical', 'Hip Hop', 'Metal', 'Blues', 'Country', 'Reggae']
BPM_RANGES = {
    'Rock': (60, 140),
    'Pop': (90, 130),
    'Electronic': (120, 140),
    'Jazz': (60, 120),
    'Classical': (60, 120),
    'Hip Hop': (70, 100),
    'Metal': (120, 200),
    'Blues': (60, 80),
    'Country': (80, 120),
    'Reggae': (60, 90)
}

ARTISTS = [
    'Queen', 'The Beatles', 'Led Zeppelin', 'Nirvana', 'Eagles',
    'Billie Eilish', 'The Weeknd', 'Dua Lipa', 'Ed Sheeran', 'Adele',
    'Dave Brubeck', 'Miles Davis', 'John Coltrane', 'Herbie Hancock',
    'Metallica', 'AC/DC', 'Pink Floyd', 'The Rolling Stones',
    'Taylor Swift', 'Bruno Mars', 'Lady Gaga', 'Justin Bieber',
    'Beyoncé', 'Rihanna', 'Drake', 'Kendrick Lamar', 'Eminem'
]

TRACK_TITLES = [
    'Bohemian Rhapsody', 'Stairway to Heaven', 'Smells Like Teen Spirit',
    'Hotel California', 'Bad Guy', 'Blinding Lights', 'Levitating',
    'Shape of You', 'Take Five', 'So What', 'Giant Steps', 'Kind of Blue',
    'Enter Sandman', 'Back in Black', 'Comfortably Numb', 'Satisfaction',
    'Shake It Off', 'Uptown Funk', 'Poker Face', 'Baby One More Time',
    'Halo', 'Umbrella', 'God\'s Plan', 'Humble', 'Lose Yourself'
]

def get_connection():
    return psycopg2.connect(
        host=config.DB_HOST,
        port=config.DB_PORT,
        database=config.DB_NAME,
        user=config.DB_USER,
        password=config.DB_PASSWORD
    )

def generate_test_data():
    conn = get_connection()
    cur = conn.cursor()

    print("🧹 Очистка старых данных...")
    cur.execute("TRUNCATE playlist_tracks, playlists, tracks, users RESTART IDENTITY CASCADE;")
    conn.commit()

    # ============================================================
    # 1. ПОЛЬЗОВАТЕЛИ (20 шт)
    # ============================================================
    print(f"👤 Создание {USERS_COUNT} пользователей...")
    usernames = [f'user_{i+1}' for i in range(USERS_COUNT)]
    user_ids = []

    for username in usernames:
        cur.execute("""
            INSERT INTO users (username, email, hashed_password, is_admin)
            VALUES (%s, %s, '$2b$12$7MpHSq5jP9nX3d0qWX1L5.9G2P8cH5Q8T3K9N1M2O3P4Q5R6S7T8U', FALSE)
            RETURNING id
        """, (username, f'{username}@test.ru'))
        user_ids.append(cur.fetchone()[0])

    # ============================================================
    # 2. ТРЕКИ (100 шт)
    # ============================================================
    print(f"🎵 Создание {TRACKS_COUNT} треков...")
    track_ids = []

    for i in range(TRACKS_COUNT):
        track_id = f"TR{i+1:03d}"
        title = random.choice(TRACK_TITLES) + f" {i+1}"
        artist = random.choice(ARTISTS)
        genre = random.choice(GENRES)
        bpm_min, bpm_max = BPM_RANGES.get(genre, (60, 140))
        bpm = round(random.uniform(bpm_min, bpm_max), 1)
        energy = round(random.uniform(0.2, 0.95), 2)
        total_plays = random.randint(0, 10000)

        cur.execute("""
            INSERT INTO tracks (track_id, title, artist, genre, bpm, energy, total_plays)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            RETURNING track_id
        """, (track_id, title, artist, genre, bpm, energy, total_plays))
        track_ids.append(cur.fetchone()[0])

    # ============================================================
    # 3. ПЛЕЙЛИСТЫ (50 шт)
    # ============================================================
    print(f"📁 Создание {PLAYLISTS_COUNT} плейлистов...")
    playlist_ids = []

    playlist_names = [
        'Rock Classics', 'Pop Hits', 'Jazz Favorites', 'Electronic Beats',
        'Chill Vibes', 'Workout Mix', 'Study Session', 'Road Trip',
        'Party Anthems', 'Sleep Playlist', 'Morning Coffee', 'Evening Jazz',
        'Gym Motivation', 'Focus Music', 'Relaxing Piano', 'Acoustic Covers',
        '80s Hits', '90s Nostalgia', '2000s Pop', 'Indie Folk'
    ]

    for i in range(PLAYLISTS_COUNT):
        user_id = random.choice(user_ids)
        name = random.choice(playlist_names) + f" {i+1}"

        cur.execute("""
            INSERT INTO playlists (user_id, name)
            VALUES (%s, %s)
            RETURNING id
        """, (user_id, name))
        playlist_ids.append(cur.fetchone()[0])

    # ============================================================
    # 4. ТРЕКИ В ПЛЕЙЛИСТАХ
    # ============================================================
    print("🔗 Добавление треков в плейлисты...")

    total_added = 0
    for playlist_id in playlist_ids:
        # Каждый плейлист получает 3-20 треков
        count = random.randint(3, MAX_TRACKS_IN_PLAYLIST)
        selected_tracks = random.sample(track_ids, min(count, len(track_ids)))
        
        for track_id in selected_tracks:
            cur.execute("""
                INSERT INTO playlist_tracks (playlist_id, track_id)
                VALUES (%s, %s)
                ON CONFLICT DO NOTHING
            """, (playlist_id, track_id))
            total_added += 1

    conn.commit()
    cur.close()
    conn.close()

    print("=" * 60)
    print("✅ ТЕСТОВЫЕ ДАННЫЕ СОЗДАНЫ")
    print("=" * 60)
    print(f"   👤 Пользователей: {USERS_COUNT}")
    print(f"   🎵 Треков:       {TRACKS_COUNT}")
    print(f"   📁 Плейлистов:   {PLAYLISTS_COUNT}")
    print(f"   🔗 Связей:       {total_added}")
    print("=" * 60)


if __name__ == "__main__":
    generate_test_data()