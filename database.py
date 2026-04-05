import aiosqlite

DB_NAME = "db.db"


async def setup_db():
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("""
        CREATE TABLE IF NOT EXISTS user_permissions (
            guild_id INTEGER,
            user_id INTEGER,
            permission TEXT,
            allowed INTEGER,
            PRIMARY KEY (guild_id, user_id, permission)
        )
        """)

        await db.execute("""
        CREATE TABLE IF NOT EXISTS role_permissions (
            guild_id INTEGER,
            role_id INTEGER,
            permission TEXT,
            allowed INTEGER,
            PRIMARY KEY (guild_id, role_id, permission)
        )
        """)

        await db.commit()