import uvicorn
from app.utils.config import config

if __name__ == "__main__":
    print("=" * 50)
    print("MUSIC RECOMMENDATION SYSTEM")
    print("=" * 50)
    print(f"Config:")
    print(f"   - DB: {config.DB_HOST}:{config.DB_PORT}/{config.DB_NAME}")
    print(f"   - Alpha (hybrid weight): {config.ALPHA}")
    print(f"   - Top N: {config.TOP_N}")
    print("=" * 50)
    print(f"Starting server at http://{config.API_HOST}:{config.API_PORT}")
    print(f"API Docs: http://{config.API_HOST}:{config.API_PORT}/docs")
    print("=" * 50)
    
    uvicorn.run(
        "app.main:app",
        host=config.API_HOST,
        port=config.API_PORT,
        reload=config.API_RELOAD,
        log_level="info"
    )