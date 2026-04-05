import discord
from discord.ext import commands
from discord import app_commands
from utils.permissions import has_permission


def emb(title, desc):
    return discord.Embed(title=f"😈 {title}", description=desc, color=discord.Color.red())


class AnuncioModal(discord.ui.Modal, title="📢 Crear anuncio High Staff"):
    titulo = discord.ui.TextInput(label="Título", max_length=100)
    descripcion = discord.ui.TextInput(
        label="Descripción",
        style=discord.TextStyle.paragraph,
        max_length=2000
    )

    def __init__(self, canal: discord.TextChannel):
        super().__init__()
        self.canal = canal

    async def on_submit(self, interaction: discord.Interaction):
        anuncio = discord.Embed(
            title=f"📢 {self.titulo}",
            description=self.descripcion,
            color=discord.Color.red()
        )
        anuncio.set_footer(
            text=f"Enviado por {interaction.user}",
            icon_url=interaction.user.display_avatar.url
        )

        await self.canal.send(embed=anuncio)
        await interaction.response.send_message(
            embed=emb("Anuncio enviado", f"Se envió en {self.canal.mention}"),
            ephemeral=True
        )


class AnnounceChannelSelect(discord.ui.ChannelSelect):
    def __init__(self):
        super().__init__(
            placeholder="Selecciona el canal del anuncio",
            channel_types=[discord.ChannelType.text]
        )

    async def callback(self, interaction: discord.Interaction):
        canal = self.values[0]
        await interaction.response.send_modal(AnuncioModal(canal))


class AnuncioView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=120)
        self.add_item(AnnounceChannelSelect())


class Anuncios(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="anuncio", description="Crear anuncio para High Staff")
    async def anuncio(self, interaction: discord.Interaction):
        if not await has_permission(interaction.user, "announce"):
            return await interaction.response.send_message(
                "💀 Este comando es solo para High Staff",
                ephemeral=True
            )

        await interaction.response.send_message(
            "📢 Selecciona el canal donde quieres mandar el anuncio",
            view=AnuncioView(),
            ephemeral=True
        )