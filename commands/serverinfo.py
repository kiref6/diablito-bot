import discord
from discord.ext import commands
from discord import app_commands
from utils.permissions import has_permission


class ServerInfo(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="serverinfo", description="Ver información del servidor")
    async def serverinfo(self, interaction: discord.Interaction):
        if not await has_permission(interaction.user, "serverinfo"):
            return await interaction.response.send_message("💀 Sin permiso", ephemeral=True)

        guild = interaction.guild

        embed = discord.Embed(
            title=f"😈 {guild.name}",
            color=discord.Color.red()
        )

        if guild.icon:
            embed.set_thumbnail(url=guild.icon.url)

        embed.add_field(name="Miembros", value=str(guild.member_count), inline=True)
        embed.add_field(name="Roles", value=str(len(guild.roles)), inline=True)
        embed.add_field(name="Canales", value=str(len(guild.channels)), inline=True)
        embed.add_field(name="Owner", value=str(guild.owner), inline=False)
        embed.add_field(name="ID", value=str(guild.id), inline=False)

        await interaction.response.send_message(embed=embed)