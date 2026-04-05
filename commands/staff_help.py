import discord
from discord.ext import commands
from discord import app_commands
from utils.permissions import has_permission

OWNER_ROLE_ID = 941152961806082109
MANAGER_ROLE_ID = 941372695059243008
ADMIN_ROLE_ID = 1280645635644854393
MOD_ROLE_ID = 941156046154649623
HELPER_ROLE_ID = 1280652978671325227
STAFF_GUIDE_ROLE_ID = 1490440248658886726


def role_ping(role_id: int) -> str:
    return f"<@&{role_id}>"


class StaffHelp(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="staffhelp", description="Guía de comandos del staff")
    async def staffhelp(self, interaction: discord.Interaction):
        if not await has_permission(interaction.user, "staffhelp"):
            return await interaction.response.send_message("💀 Sin permiso", ephemeral=True)

        embed = discord.Embed(
            title="😈 Guía de High Staff",
            description="Roles y permisos del sistema de High Staff.",
            color=discord.Color.red()
        )

        embed.add_field(
            name="👑 Acceso total",
            value=(
                f"• {role_ping(OWNER_ROLE_ID)}\n"
                "  Puede usar **todos** los comandos del bot."
            ),
            inline=False
        )

        embed.add_field(
            name="🛡️ High Staff",
            value=(
                f"• {role_ping(MANAGER_ROLE_ID)}\n"
                "  `/anuncio`, `/warn`, `/mute`, `/ban`, `/clear`, `/staffhelp`, `/perm_panel`, `/serverinfo`\n\n"
                f"• {role_ping(ADMIN_ROLE_ID)}\n"
                "  `/anuncio`, `/warn`, `/mute`, `/ban`, `/clear`, `/staffhelp`, `/perm_panel`, `/serverinfo`"
            ),
            inline=False
        )

        embed.add_field(
            name="🔨 Moderación",
            value=(
                f"• {role_ping(MOD_ROLE_ID)}\n"
                "  `/mute`, `/warn`\n\n"
                f"• {role_ping(HELPER_ROLE_ID)}\n"
                "  `/warn`"
            ),
            inline=False
        )

        embed.add_field(
            name="📘 Staff info",
            value=(
                f"• {role_ping(STAFF_GUIDE_ROLE_ID)}\n"
                "  `/staffhelp`"
            ),
            inline=False
        )

        embed.add_field(
            name="⚙️ Gestión",
            value=(
                "• `/perm_panel` → dar o quitar permisos por rol o usuario\n"
                "• `/serverinfo` → ver información del servidor\n"
                "• El owner del servidor siempre tiene acceso total"
            ),
            inline=False
        )

        await interaction.response.send_message(embed=embed, ephemeral=True)