import aiosqlite
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "bot.db"

async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                username TEXT,
                first_name TEXT,
                language TEXT DEFAULT 'uz',
                joined_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS downloads (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                media_type TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        await db.commit()

async def add_user(user_id: int, username: str | None, first_name: str | None):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            INSERT INTO users(user_id, username, first_name)
            VALUES (?, ?, ?)
            ON CONFLICT(user_id) DO UPDATE SET
                username=excluded.username, first_name=excluded.first_name
        """, (user_id, username, first_name))
        await db.commit()

async def set_language(user_id: int, language: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("UPDATE users SET language=? WHERE user_id=?", (language, user_id))
        await db.commit()

async def get_language(user_id: int) -> str:
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute("SELECT language FROM users WHERE user_id=?", (user_id,))
        row = await cur.fetchone()
        return row[0] if row and row[0] else "uz"

async def add_download(user_id: int, media_type: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("INSERT INTO downloads(user_id, media_type) VALUES (?, ?)", (user_id, media_type))
        await db.commit()

async def get_stats():
    async with aiosqlite.connect(DB_PATH) as db:
        users = (await (await db.execute("SELECT COUNT(*) FROM users")).fetchone())[0]
        downloads = (await (await db.execute("SELECT COUNT(*) FROM downloads")).fetchone())[0]
        videos = (await (await db.execute("SELECT COUNT(*) FROM downloads WHERE media_type='video'")).fetchone())[0]
        audios = (await (await db.execute("SELECT COUNT(*) FROM downloads WHERE media_type='audio'")).fetchone())[0]
        return users, downloads, videos, audios
