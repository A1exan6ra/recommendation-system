import psycopg2
from psycopg2.extras import RealDictCursor
from app.utils.config import config

def get_connection():
    return psycopg2.connect(
        host=config.DB_HOST,
        port=config.DB_PORT,
        database=config.DB_NAME,
        user=config.DB_USER,
        password=config.DB_PASSWORD
    )

def execute_query(query, params=None, fetch=True):
    conn = get_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    
    try:
        cur.execute(query, params)
        
        if fetch and (query.strip().upper().startswith('SELECT') or 'RETURNING' in query.upper()):
            result = cur.fetchall()
            return result
        else:
            conn.commit()
            return None
    finally:
        cur.close()
        conn.close()

def execute_many(query: str, params_list: list):
    conn = get_connection()
    cur = conn.cursor()
    
    try:
        cur.executemany(query, params_list)
        conn.commit()
        return cur.rowcount
    finally:
        cur.close()
        conn.close()