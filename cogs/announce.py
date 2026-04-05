import discord
from discord.ext import commands
from discord import app_commands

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
        super().__init__(timeout=None)
        self.add_item(CanalSelect())


class Anuncios(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="anuncio", description="Crear anuncio")
    async def anuncio(self, interaction: discord.Interaction):
        await interaction.response.send_message(
            "📢 Selecciona canal para el anuncio",
            view=AnuncioView(),
            ephemeral=True
        )


async def setup(bot):
    await bot.add_cog(Anuncios(bot))