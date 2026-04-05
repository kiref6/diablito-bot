from dotenv import load_dotenv
load_dotenv()  # 🔥 Carga variables del .env

import os
import discord
from discord.ext import commands

from database import setup_db
from cogs.moderation import Moderation
from cogs.system import System
from cogs.panel import Panel

# 🔐 Obtener token seguro
TOKEN = os.getenv("TOKEN")

# ⚠️ Verificación de seguridad
if not TOKEN:
    raise ValueError("❌ TOKEN no encontrado. Revisa tu archivo .env")

intents = discord.Intents.all()

bot = commands.Bot(
    command_prefix="!",
    intents=intents,
    help_command=None
)

# 🚀 Evento al iniciar
@bot.event
async def on_ready():
    await setup_db()

    # evitar duplicar cogs si reinicia
    if not bot.cogs:
        await bot.add_cog(Moderation(bot))
        await bot.add_cog(System(bot))
        await bot.add_cog(Panel(bot))

    await bot.tree.sync()

    print(f"😈 Bot conectado como {bot.user}")

# ⚠️ Manejo de errores básico
@bot.event
async def on_command_error(ctx, error):
    await ctx.send(f"⚠️ Error: {error}")

# 🚀 Ejecutar bot
bot.run(TOKEN)