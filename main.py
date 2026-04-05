from dotenv import load_dotenv
load_dotenv()

import os
import discord
from discord.ext import commands

from database import setup_db

from commands.announce import Anuncios
from commands.permission_panel import PermissionPanel
from commands.staff_help import StaffHelp
from commands.serverinfo import ServerInfo

TOKEN = os.getenv("TOKEN")

if not TOKEN:
    raise ValueError("❌ TOKEN no encontrado. Revisa tu .env o las variables de Railway")

# ID de tu servidor
GUILD_ID = 940849441445937152

intents = discord.Intents.all()

bot = commands.Bot(
    command_prefix="!",
    intents=intents,
    help_command=None
)


async def load_cogs():
    await bot.add_cog(Anuncios(bot))
    await bot.add_cog(PermissionPanel(bot))
    await bot.add_cog(StaffHelp(bot))
    await bot.add_cog(ServerInfo(bot))


@bot.event
async def setup_hook():
    await setup_db()
    await load_cogs()

    guild = discord.Object(id=GUILD_ID)

    # 💀 limpiar comandos viejos cacheados
    bot.tree.clear_commands(guild=guild)

    # copiar y sincronizar de nuevo
    bot.tree.copy_global_to(guild=guild)
    synced = await bot.tree.sync(guild=guild)

    print(f"🔥 Comandos reseteados y sincronizados: {len(synced)}")


@bot.event
async def on_ready():
    print(f"😈 Bot conectado como {bot.user}")


@bot.event
async def on_command_error(ctx, error):
    await ctx.send(f"⚠️ Error: {error}")


bot.run(TOKEN)