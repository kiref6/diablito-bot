import discord
from discord.ext import commands
from discord import app_commands

class Avatar(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="avatar", description="Ver avatar de usuario")
    async def avatar(self, interaction: discord.Interaction, user: discord.Member = None):
        user = user or interaction.user

        avatar_url = user.display_avatar.replace(size=1024).url

        embed = discord.Embed(
            title=f"😈 Avatar de {user}",
            color=discord.Color.red()
        )

        embed.set_image(url=avatar_url)
        embed.set_author(name=user.name, icon_url=avatar_url)
        embed.set_footer(text="Diablito Bot 😈")

        await interaction.response.send_message(embed=embed)