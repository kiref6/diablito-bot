import discord
import re
import asyncio
import random
from discord.ext import commands
from discord import app_commands
import aiosqlite

def embed(titulo, descripcion):
    return discord.Embed(title=f"😈 {titulo}", description=descripcion, color=0xff0000)

# patrones anti insultos (detecta con espacios)
patterns = [
    r'i\s*d\s*i\s*o\s*t\s*a',
    r'f\s*u\s*c\s*k',
    r'p\s*u\s*t\s*a'
]

class System(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.cooldowns = {}

    # ========================
    # 📢 LOGS
    # ========================
    async def log(self, guild, texto):
        async with aiosqlite.connect("db.db") as db:
            cur = await db.execute(
                "SELECT log_channel FROM config WHERE guild_id=?",
                (guild.id,)
            )
            row = await cur.fetchone()

            if row and row[0]:
                canal = self.bot.get_channel(row[0])
                if canal:
                    await canal.send(embed=embed("LOG", texto))

    # ========================
    # 🚫 FILTRO + ANTISPAM
    # ========================
    @commands.Cog.listener()
    async def on_message(self, message):
        if message.author.bot:
            return

        uid = message.author.id

        # ---- ANTI INSULTOS ----
        texto = re.sub(r'[^a-z\s]', '', message.content.lower())

        if any(re.search(p, texto) for p in patterns):
            await message.delete()

            await message.channel.send(
                embed=embed("Advertencia", f"{message.author.mention} lenguaje prohibido")
            )

            await self.log(message.guild, f"{message.author} dijo insultos")
            return

        # ---- ANTI SPAM ----
        now = asyncio.get_event_loop().time()

        if uid in self.cooldowns and now - self.cooldowns[uid] < 1:
            return

        self.cooldowns[uid] = now


    # ========================
    # 👤 AVATAR PRO
    # ========================
    @commands.command()
    async def avatar(self, ctx, member: discord.Member = None):
        member = member or ctx.author

        emb = discord.Embed(
            title=f"Avatar de {member.name}",
            color=0xff0000
        )

        emb.set_author(
            name=member.name,
            icon_url=member.display_avatar.url
        )

        emb.set_image(url=member.display_avatar.url)
        emb.set_footer(text="Diablito Bot 😈")

        await ctx.send(embed=emb)

    # ========================
    # 🎮 JUEGOS
    # ========================
    @commands.command()
    async def dado(self, ctx):
        await ctx.send(f"🎲 Resultado: {random.randint(1,6)}")

    @commands.command()
    async def coinflip(self, ctx):
        await ctx.send(random.choice(["cara 😈", "cruz 🔥"]))

    @commands.command()
    async def ppt(self, ctx, opcion):
        opciones = ["piedra", "papel", "tijera"]
        bot = random.choice(opciones)

        if opcion not in opciones:
            return await ctx.send("Usa: piedra / papel / tijera")

        if opcion == bot:
            res = "Empate 😐"
        elif (opcion == "piedra" and bot == "tijera") or \
             (opcion == "papel" and bot == "piedra") or \
             (opcion == "tijera" and bot == "papel"):
            res = "Ganaste 😈"
        else:
            res = "Perdiste 🔥"

        await ctx.send(f"Tú: {opcion} | Yo: {bot} → {res}")

    # ========================
    # ⚙️ CONFIG LOGS
    # ========================
    @app_commands.command(name="setlog")
    async def setlog(self, interaction: discord.Interaction, canal: discord.TextChannel):
        async with aiosqlite.connect("db.db") as db:
            await db.execute(
                "INSERT INTO config(guild_id, log_channel) VALUES(?,?) "
                "ON CONFLICT(guild_id) DO UPDATE SET log_channel=?",
                (interaction.guild.id, canal.id, canal.id)
            )
            await db.commit()

        await interaction.response.send_message(
            embed=embed("Configuración", f"Logs activados en {canal.mention}")
        )