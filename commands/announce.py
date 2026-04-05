import discord
from discord.ext import commands
from discord import app_commands
from utils.premium import es_premium


class AnuncioModal(discord.ui.Modal, title="📢 Crear Anuncio"):
    titulo = discord.ui.TextInput(label="Título", max_length=100)
    descripcion = discord.ui.TextInput(label="Descripción", style=discord.TextStyle.paragraph)

    def __init__(self, canal):
        super().__init__()
        self.canal = canal

    async def on_submit(self, interaction: discord.Interaction):
        embed = discord.Embed(
            title=f"📢 {self.titulo}",
            description=self.descripcion,
            color=discord.Color.red()
        )

        embed.set_footer(text=f"Enviado por {interaction.user}")
        await self.canal.send(embed=embed)

        await interaction.response.send_message("✅ Anuncio enviado", ephemeral=True)


class CanalSelect(discord.ui.ChannelSelect):
    def __init__(self):
        super().__init__(channel_types=[discord.ChannelType.text])

    async def callback(self, interaction: discord.Interaction):
        canal = self.values[0]
        await interaction.response.send_modal(AnuncioModal(canal))


class AnuncioView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=60)
        self.add_item(CanalSelect())


class Anuncios(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="anuncio", description="Crear anuncio premium")
    async def anuncio(self, interaction: discord.Interaction):

        # 🔐 SOLO PREMIUM
        if not es_premium(interaction.user):
            return await interaction.response.send_message(
                "💀 Este comando es solo para usuarios premium",
                ephemeral=True
            )

        await interaction.response.send_message(
            "📢 Selecciona canal para el anuncio",
            view=AnuncioView(),
            ephemeral=True
        )