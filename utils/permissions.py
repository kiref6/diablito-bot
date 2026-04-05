import aiosqlite
from database import DB_NAME

# ROLES
OWNER_ROLE_ID = 941152961806082109
MANAGER_ROLE_ID = 941372695059243008
ADMIN_ROLE_ID = 1280645635644854393
MOD_ROLE_ID = 941156046154649623
HELPER_ROLE_ID = 1280652978671325227
STAFF_GUIDE_ROLE_ID = 1490440248658886726

ALL_PERMISSIONS = {
    "announce",
    "warn",
    "mute",
    "ban",
    "clear",
    "staffhelp",
    "config",
    "serverinfo"
}

DEFAULT_ROLE_PERMISSIONS = {
    OWNER_ROLE_ID: ALL_PERMISSIONS,
    MANAGER_ROLE_ID: ALL_PERMISSIONS,
    ADMIN_ROLE_ID: ALL_PERMISSIONS,
    MOD_ROLE_ID: {"warn", "mute"},
    HELPER_ROLE_ID: {"warn"},
    STAFF_GUIDE_ROLE_ID: {"staffhelp"}
}


def is_owner(member):
    return member.guild and member.guild.owner_id == member.id


async def has_permission(member, permission):
    if member.guild is None:
        return False

    # owner real del servidor = acceso total
    if is_owner(member):
        return True

    # 1. permisos manuales por usuario
    async with aiosqlite.connect(DB_NAME) as db:
        cur = await db.execute("""
        SELECT allowed FROM user_permissions
        WHERE guild_id=? AND user_id=? AND permission=?
        """, (member.guild.id, member.id, permission))
        row = await cur.fetchone()

    if row is not None:
        return bool(row[0])

    # 2. permisos manuales por rol
    for role in member.roles:
        async with aiosqlite.connect(DB_NAME) as db:
            cur = await db.execute("""
            SELECT allowed FROM role_permissions
            WHERE guild_id=? AND role_id=? AND permission=?
            """, (member.guild.id, role.id, permission))
            row = await cur.fetchone()

        if row is not None:
            return bool(row[0])

    # 3. permisos por defecto según rol
    for role in member.roles:
        if role.id in DEFAULT_ROLE_PERMISSIONS:
            if permission in DEFAULT_ROLE_PERMISSIONS[role.id]:
                return True

    return False


async def grant_user_permission(guild_id, user_id, permission):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("""
        INSERT OR REPLACE INTO user_permissions (guild_id, user_id, permission, allowed)
        VALUES (?, ?, ?, 1)
        """, (guild_id, user_id, permission))
        await db.commit()


async def revoke_user_permission(guild_id, user_id, permission):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("""
        INSERT OR REPLACE INTO user_permissions (guild_id, user_id, permission, allowed)
        VALUES (?, ?, ?, 0)
        """, (guild_id, user_id, permission))
        await db.commit()


async def grant_role_permission(guild_id, role_id, permission):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("""
        INSERT OR REPLACE INTO role_permissions (guild_id, role_id, permission, allowed)
        VALUES (?, ?, ?, 1)
        """, (guild_id, role_id, permission))
        await db.commit()


async def revoke_role_permission(guild_id, role_id, permission):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("""
        INSERT OR REPLACE INTO role_permissions (guild_id, role_id, permission, allowed)
        VALUES (?, ?, ?, 0)
        """, (guild_id, role_id, permission))
        await db.commit()