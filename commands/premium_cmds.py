import discord
from discord.ext import commands
from discord import app_commands

class Premium(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="premium", description="Ver estado premium")
    async def premium(self, interaction: discord.Interaction):
        roles = [r.name for r in interaction.user.roles]

        if "Diablito Premium" in roles:
            msg = "😈 Eres usuario PREMIUM"
        else:
            msg = "💀 No tienes premium"

        embed = discord.Embed(
            title="Estado Premium",
            description=msg,
            color=discord.Color.red()
        )

        await interaction.response.send_message(embed=embed)