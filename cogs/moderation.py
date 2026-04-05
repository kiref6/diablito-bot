import discord
from discord.ext import commands
from discord import app_commands


class CanalSelect(discord.ui.ChannelSelect):
    def __init__(self):
        super().__init__(
            placeholder="Selecciona canal",
            channel_types=[discord.ChannelType.text]
        )

    async def callback(self, interaction: discord.Interaction):
        self.view.canal = self.values[0]
        await interaction.response.send_message(f"Canal: {self.view.canal.mention}", ephemeral=True)


class ClearView(discord.ui.View):
    def __init__(self, author):
        super().__init__(timeout=60)
        self.author = author
        self.canal = None
        self.cantidad = None

        self.add_item(CanalSelect())

    async def interaction_check(self, interaction):
        return interaction.user == self.author

    @discord.ui.select(
        placeholder="Cantidad de mensajes",
        options=[
            discord.SelectOption(label="5", value="5"),
            discord.SelectOption(label="10", value="10"),
            discord.SelectOption(label="20", value="20"),
            discord.SelectOption(label="50", value="50"),
            discord.SelectOption(label="100", value="100"),
        ]
    )
    async def cantidad(self, interaction, select):
        self.cantidad = int(select.values[0])
        await interaction.response.send_message(f"Cantidad: {self.cantidad}", ephemeral=True)

    @discord.ui.button(label="🧹 Ejecutar", style=discord.ButtonStyle.danger)
    async def ejecutar(self, interaction, button):
        if not self.canal or not self.cantidad:
            return await interaction.response.send_message("Faltan datos", ephemeral=True)

        await self.canal.purge(limit=self.cantidad)

        embed = discord.Embed(
            title="🧹 Limpieza completada",
            description=f"{self.cantidad} mensajes eliminados en {self.canal.mention}",
            color=0xff0000
        )

        await interaction.response.send_message(embed=embed)

def embed(t, d):
    return discord.Embed(title=f"😈 {t}", description=d, color=0xff0000)

class Moderation(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="kick")
    async def kick(self, interaction: discord.Interaction, member: discord.Member):
        await member.kick()
        await interaction.response.send_message(embed=embed("Kick", f"{member} expulsado"))

    @app_commands.command(name="ban")
    async def ban(self, interaction: discord.Interaction, member: discord.Member):
        await member.ban()
        await interaction.response.send_message(embed=embed("Ban", f"{member} baneado"))

    @app_commands.command(name="mute")
    async def mute(self, interaction: discord.Interaction, member: discord.Member):
        role = discord.utils.get(interaction.guild.roles, name="Muted")
        if role:
            await member.add_roles(role)
            await interaction.response.send_message(embed=embed("Mute", f"{member} silenciado"))
        else:
            await interaction.response.send_message("Crea un rol llamado Muted")

    @app_commands.command(name="clear")
    async def clear(self, interaction: discord.Interaction, cantidad: int, canal: discord.TextChannel):
        await canal.purge(limit=cantidad)
        await interaction.response.send_message(embed=embed("Clear", f"{cantidad} mensajes borrados en {canal.mention}"), ephemeral=True)