from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import tracks_router, users_router, playlists_router, recommendations_router
from app.database.models import init_db
from app.api.auth import router as auth_router
from app.api.likes import router as likes_router
from app.api.history import router as history_router
from app.api.admin import router as admin_router

# FastAPI
app = FastAPI(
    title="Music Recommendation System API",
    description="""
    Гибридная система музыкальных рекомендаций
    
    
Это API предоставляет музыкальные рекомендации, используя гибридный подход:
 - Совместная фильтрация : Находит пользователей со схожими вкусами
 - Фильтрация на основе контента : Использует особенности трека (жанр, BPM, энергетика)
 - Гибридный метод : Сочетает в себе оба метода для получения более качественных рекомендаций

Функции:

 - Управление треками (CRUD)
 - Управление пользователями (CRUD)
 - Управление списками воспроизведения
 - Гибридные рекомендации
 - Рекомендации по холодному запуску для новых пользователей
 - Сравнение алгоритмов
    """,
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Startup event
@app.on_event("startup")
async def startup_event():
    init_db()
    print("🚀 Music Recommendation System started")
    print(f"📊 Alpha (collaborative weight): {app.state.alpha if hasattr(app.state, 'alpha') else 0.6}")

# Shutdown event
@app.on_event("shutdown")
async def shutdown_event():
    print("👋 Shutting down...")

# Include routers
app.include_router(tracks_router, prefix="/api")
app.include_router(users_router, prefix="/api")
app.include_router(playlists_router, prefix="/api")
app.include_router(recommendations_router, prefix="/api")

# Root endpoint
@app.get("/", tags=["System"])
async def root():
    return {
        "name": "Music Recommendation System",
        "version": "2.0.0",
        "status": "running",
        "endpoints": {
            "docs": "/docs",
            "redoc": "/redoc",
            "api": {
                "tracks": "/api/tracks",
                "users": "/api/users",
                "playlists": "/api/playlists",
                "recommendations": "/api/recommendations/user/{user_id}"
            }
        }
    }

# Health check
@app.get("/health", tags=["System"])
async def health_check():
    return {"status": "healthy", "service": "music-recommendation"}

app.include_router(auth_router)
app.include_router(likes_router, prefix="/api")