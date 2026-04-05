import discord
import aiosqlite
from discord.ext import commands
from discord import app_commands

from database import DB_NAME
from utils.permissions import (
    has_permission,
    grant_user_permission,
    revoke_user_permission,
    get_user_permission_overrides,
    ALL_PERMISSIONS
)


def red_embed(title, desc):
    return discord.Embed(title=f"😈 {title}", description=desc, color=discord.Color.red())


class AdminConfig(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="setmodlog", description="Configura el canal de logs de moderación")
    async def setmodlog(self, interaction: discord.Interaction, canal: discord.TextChannel):
        if not await has_permission(interaction.user, "config"):
            return await interaction.response.send_message("💀 No tienes permiso", ephemeral=True)

        async with aiosqlite.connect(DB_NAME) as db:
            await db.execute("""
                INSERT INTO guild_config (guild_id, mod_log_channel_id)
                VALUES (?, ?)
                ON CONFLICT(guild_id)
                DO UPDATE SET mod_log_channel_id=excluded.mod_log_channel_id
            """, (interaction.guild.id, canal.id))
            await db.commit()

        await interaction.response.send_message(
            embed=red_embed("Canal de logs", f"Ahora los logs de moderación van a {canal.mention}"),
            ephemeral=True
        )

    @app_commands.command(name="grantperm", description="Dar permiso manual a un usuario")
    @app_commands.describe(permission="announce, warn, mute, ban, staffhelp, config, serverinfo, clear")
    async def grantperm(self, interaction: discord.Interaction, usuario: discord.Member, permission: str):
        if not await has_permission(interaction.user, "config"):
            return await interaction.response.send_message("💀 No tienes permiso", ephemeral=True)

        permission = permission.lower().strip()
        if permission not in ALL_PERMISSIONS:
            return await interaction.response.send_message(
                f"Permiso inválido. Usa uno de: {', '.join(sorted(ALL_PERMISSIONS))}",
                ephemeral=True
            )

        await grant_user_permission(interaction.guild.id, usuario.id, permission)
        await interaction.response.send_message(
            embed=red_embed("Permiso otorgado", f"Se otorgó `{permission}` a {usuario.mention}"),
            ephemeral=True
        )

    @app_commands.command(name="revokeperm", description="Revocar permiso manual a un usuario")
    @app_commands.describe(permission="announce, warn, mute, ban, staffhelp, config, serverinfo, clear")
    async def revokeperm(self, interaction: discord.Interaction, usuario: discord.Member, permission: str):
        if not await has_permission(interaction.user, "config"):
            return await interaction.response.send_message("💀 No tienes permiso", ephemeral=True)

        permission = permission.lower().strip()
        if permission not in ALL_PERMISSIONS:
            return await interaction.response.send_message(
                f"Permiso inválido. Usa uno de: {', '.join(sorted(ALL_PERMISSIONS))}",
                ephemeral=True
            )

        await revoke_user_permission(interaction.guild.id, usuario.id, permission)
        await interaction.response.send_message(
            embed=red_embed("Permiso revocado", f"Se revocó `{permission}` a {usuario.mention}"),
            ephemeral=True
        )

    @app_commands.command(name="permisos", description="Ver overrides de permisos de un usuario")
    async def permisos(self, interaction: discord.Interaction, usuario: discord.Member):
        if not await has_permission(interaction.user, "config"):
            return await interaction.response.send_message("💀 No tienes permiso", ephemeral=True)

        rows = await get_user_permission_overrides(interaction.guild.id, usuario.id)

        if not rows:
            return await interaction.response.send_message(
                embed=red_embed("Permisos manuales", f"{usuario.mention} no tiene overrides manuales."),
                ephemeral=True
            )

        texto = "\n".join(
            f"- `{perm}` → {'✅ permitido' if allowed else '❌ revocado'}"
            for perm, allowed in rows
        )

        await interaction.response.send_message(
            embed=red_embed("Permisos manuales", f"Usuario: {usuario.mention}\n\n{texto}"),
            ephemeral=True
        )