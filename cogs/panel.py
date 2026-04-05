import discord, random
from discord.ext import commands
from discord import app_commands

class View(discord.ui.View):
    @discord.ui.button(label="🎲 Dado", style=discord.ButtonStyle.primary)
    async def dado(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_message(f"🎲 {random.randint(1,6)}")

class Panel(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="panel")
    async def panel(self, interaction: discord.Interaction):
        await interaction.response.send_message("😈 Panel del diablito", view=View())