import discord
import aiosqlite

from datetime import datetime, timedelta, timezone
from discord.ext import commands, tasks
from discord import app_commands

from database import DB_NAME
from utils.permissions import has_permission


def red_embed(title, desc):
    return discord.Embed(title=f"😈 {title}", description=desc, color=discord.Color.red())


async def get_mod_log_channel(guild_id: int):
    async with aiosqlite.connect(DB_NAME) as db:
        cur = await db.execute("""
            SELECT mod_log_channel_id
            FROM guild_config
            WHERE guild_id=?
        """, (guild_id,))
        row = await cur.fetchone()
    return row[0] if row and row[0] else None


async def send_mod_log(bot, guild: discord.Guild, embed: discord.Embed):
    channel_id = await get_mod_log_channel(guild.id)
    if not channel_id:
        return
    channel = bot.get_channel(channel_id)
    if channel:
        await channel.send(embed=embed)


class WarnModal(discord.ui.Modal, title="⚠️ Advertir usuario"):
    motivo = discord.ui.TextInput(label="Motivo", style=discord.TextStyle.paragraph, max_length=500)

    def __init__(self, cog, target: discord.Member, moderator: discord.Member):
        super().__init__()
        self.cog = cog
        self.target = target
        self.moderator = moderator

    async def on_submit(self, interaction: discord.Interaction):
        async with aiosqlite.connect(DB_NAME) as db:
            await db.execute("""
                INSERT INTO warnings (guild_id, user_id, count)
                VALUES (?, ?, 1)
                ON CONFLICT(guild_id, user_id)
                DO UPDATE SET count=count+1
            """, (interaction.guild.id, self.target.id))
            cur = await db.execute("""
                SELECT count FROM warnings
                WHERE guild_id=? AND user_id=?
            """, (interaction.guild.id, self.target.id))
            row = await cur.fetchone()
            await db.commit()

        warns = row[0]

        emb = red_embed(
            "Warn aplicado",
            f"Usuario: {self.target.mention}\nModerador: {self.moderator.mention}\nMotivo: {self.motivo}\nTotal warns: **{warns}**"
        )
        await interaction.response.send_message(embed=emb)

        log_emb = red_embed(
            "Log de warn",
            f"Usuario: {self.target} (`{self.target.id}`)\nModerador: {self.moderator}\nMotivo: {self.motivo}\nTotal warns: **{warns}**"
        )
        await send_mod_log(self.cog.bot, interaction.guild, log_emb)


class DurationSelect(discord.ui.Select):
    def __init__(self, options, placeholder):
        super().__init__(placeholder=placeholder, min_values=1, max_values=1, options=options)

    async def callback(self, interaction: discord.Interaction):
        self.view.selected_value = self.values[0]
        await interaction.response.send_message(f"✅ Seleccionado: `{self.values[0]}`", ephemeral=True)


class MuteReasonModal(discord.ui.Modal, title="🔇 Motivo del mute"):
    motivo = discord.ui.TextInput(label="Motivo", style=discord.TextStyle.paragraph, max_length=500)

    def __init__(self, cog, target, moderator, duration_text):
        super().__init__()
        self.cog = cog
        self.target = target
        self.moderator = moderator
        self.duration_text = duration_text

    async def on_submit(self, interaction: discord.Interaction):
        mapping = {
            "10m": timedelta(minutes=10),
            "30m": timedelta(minutes=30),
            "1h": timedelta(hours=1),
            "6h": timedelta(hours=6),
            "1d": timedelta(days=1),
            "7d": timedelta(days=7),
        }

        delta = mapping[self.duration_text]
        until = discord.utils.utcnow() + delta

        await self.target.timeout(until, reason=str(self.motivo))

        emb = red_embed(
            "Mute aplicado",
            f"Usuario: {self.target.mention}\nModerador: {self.moderator.mention}\nDuración: **{self.duration_text}**\nMotivo: {self.motivo}"
        )
        await interaction.response.send_message(embed=emb)

        log_emb = red_embed(
            "Log de mute",
            f"Usuario: {self.target} (`{self.target.id}`)\nModerador: {self.moderator}\nDuración: **{self.duration_text}**\nMotivo: {self.motivo}"
        )
        await send_mod_log(self.cog.bot, interaction.guild, log_emb)


class MuteView(discord.ui.View):
    def __init__(self, cog, target, moderator):
        super().__init__(timeout=120)
        self.cog = cog
        self.target = target
        self.moderator = moderator
        self.selected_value = None

        self.add_item(DurationSelect(
            [
                discord.SelectOption(label="10 minutos", value="10m"),
                discord.SelectOption(label="30 minutos", value="30m"),
                discord.SelectOption(label="1 hora", value="1h"),
                discord.SelectOption(label="6 horas", value="6h"),
                discord.SelectOption(label="1 día", value="1d"),
                discord.SelectOption(label="7 días", value="7d"),
            ],
            "Selecciona duración del mute"
        ))

    @discord.ui.button(label="Continuar", style=discord.ButtonStyle.danger)
    async def continuar(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not self.selected_value:
            return await interaction.response.send_message("Selecciona una duración primero.", ephemeral=True)

        await interaction.response.send_modal(
            MuteReasonModal(self.cog, self.target, self.moderator, self.selected_value)
        )


class BanReasonModal(discord.ui.Modal, title="🔨 Motivo del ban"):
    motivo = discord.ui.TextInput(label="Motivo", style=discord.TextStyle.paragraph, max_length=500)

    def __init__(self, cog, target, moderator, duration_text):
        super().__init__()
        self.cog = cog
        self.target = target
        self.moderator = moderator
        self.duration_text = duration_text

    async def on_submit(self, interaction: discord.Interaction):
        await interaction.guild.ban(self.target, reason=str(self.motivo), delete_message_days=0)

        texto_duracion = self.duration_text
        if self.duration_text != "permanente":
            mapping = {
                "1h": timedelta(hours=1),
                "6h": timedelta(hours=6),
                "1d": timedelta(days=1),
                "3d": timedelta(days=3),
                "7d": timedelta(days=7),
            }
            expires_at = datetime.now(timezone.utc) + mapping[self.duration_text]

            async with aiosqlite.connect(DB_NAME) as db:
                await db.execute("""
                    INSERT INTO temp_actions (guild_id, user_id, action, expires_at, reason)
                    VALUES (?, ?, 'ban', ?, ?)
                """, (interaction.guild.id, self.target.id, expires_at.isoformat(), str(self.motivo)))
                await db.commit()

        emb = red_embed(
            "Ban aplicado",
            f"Usuario: {self.target.mention}\nModerador: {self.moderator.mention}\nDuración: **{texto_duracion}**\nMotivo: {self.motivo}"
        )
        await interaction.response.send_message(embed=emb)

        log_emb = red_embed(
            "Log de ban",
            f"Usuario: {self.target} (`{self.target.id}`)\nModerador: {self.moderator}\nDuración: **{texto_duracion}**\nMotivo: {self.motivo}"
        )
        await send_mod_log(self.cog.bot, interaction.guild, log_emb)


class BanView(discord.ui.View):
    def __init__(self, cog, target, moderator):
        super().__init__(timeout=120)
        self.cog = cog
        self.target = target
        self.moderator = moderator
        self.selected_value = None

        self.add_item(DurationSelect(
            [
                discord.SelectOption(label="1 hora", value="1h"),
                discord.SelectOption(label="6 horas", value="6h"),
                discord.SelectOption(label="1 día", value="1d"),
                discord.SelectOption(label="3 días", value="3d"),
                discord.SelectOption(label="7 días", value="7d"),
                discord.SelectOption(label="Permanente", value="permanente"),
            ],
            "Selecciona duración del ban"
        ))

    @discord.ui.button(label="Continuar", style=discord.ButtonStyle.danger)
    async def continuar(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not self.selected_value:
            return await interaction.response.send_message("Selecciona una duración primero.", ephemeral=True)

        await interaction.response.send_modal(
            BanReasonModal(self.cog, self.target, self.moderator, self.selected_value)
        )


class ClearChannelSelect(discord.ui.ChannelSelect):
    def __init__(self):
        super().__init__(
            placeholder="Selecciona canal",
            channel_types=[discord.ChannelType.text]
        )

    async def callback(self, interaction: discord.Interaction):
        self.view.selected_channel = self.values[0]
        await interaction.response.send_message(f"✅ Canal: {self.values[0].mention}", ephemeral=True)


class ClearAmountSelect(discord.ui.Select):
    def __init__(self):
        super().__init__(
            placeholder="Selecciona cantidad",
            min_values=1,
            max_values=1,
            options=[
                discord.SelectOption(label="5", value="5"),
                discord.SelectOption(label="10", value="10"),
                discord.SelectOption(label="20", value="20"),
                discord.SelectOption(label="50", value="50"),
                discord.SelectOption(label="100", value="100"),
            ]
        )

    async def callback(self, interaction: discord.Interaction):
        self.view.selected_amount = int(self.values[0])
        await interaction.response.send_message(f"✅ Cantidad: {self.values[0]}", ephemeral=True)


class ClearView(discord.ui.View):
    def __init__(self, cog, moderator):
        super().__init__(timeout=120)
        self.cog = cog
        self.moderator = moderator
        self.selected_channel = None
        self.selected_amount = None
        self.add_item(ClearChannelSelect())
        self.add_item(ClearAmountSelect())

    @discord.ui.button(label="Ejecutar clear", style=discord.ButtonStyle.danger)
    async def ejecutar(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not self.selected_channel or not self.selected_amount:
            return await interaction.response.send_message("Falta canal o cantidad.", ephemeral=True)

        await self.selected_channel.purge(limit=self.selected_amount)

        emb = red_embed(
            "Clear ejecutado",
            f"Canal: {self.selected_channel.mention}\nCantidad: **{self.selected_amount}**\nModerador: {self.moderator.mention}"
        )
        await interaction.response.send_message(embed=emb, ephemeral=True)

        log_emb = red_embed(
            "Log de clear",
            f"Canal: {self.selected_channel.mention}\nCantidad: **{self.selected_amount}**\nModerador: {self.moderator}"
        )
        await send_mod_log(self.cog.bot, interaction.guild, log_emb)


class Moderation(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.check_temp_actions.start()

    def cog_unload(self):
        self.check_temp_actions.cancel()

    @tasks.loop(minutes=1)
    async def check_temp_actions(self):
        now = datetime.now(timezone.utc)

        async with aiosqlite.connect(DB_NAME) as db:
            cur = await db.execute("""
                SELECT id, guild_id, user_id, action, expires_at
                FROM temp_actions
            """)
            rows = await cur.fetchall()

            for action_id, guild_id, user_id, action, expires_at in rows:
                expires_dt = datetime.fromisoformat(expires_at)
                if now >= expires_dt:
                    guild = self.bot.get_guild(guild_id)
                    if guild and action == "ban":
                        try:
                            user = await self.bot.fetch_user(user_id)
                            await guild.unban(user, reason="Tempban expirado")
                            emb = red_embed(
                                "Tempban expirado",
                                f"Se desbaneó automáticamente a `{user}` (`{user_id}`)"
                            )
                            await send_mod_log(self.bot, guild, emb)
                        except Exception:
                            pass

                    await db.execute("DELETE FROM temp_actions WHERE id=?", (action_id,))

            await db.commit()

    @app_commands.command(name="warn", description="Advertir a un usuario")
    async def warn(self, interaction: discord.Interaction, usuario: discord.Member):
        if not await has_permission(interaction.user, "warn"):
            return await interaction.response.send_message("💀 No tienes permiso", ephemeral=True)

        await interaction.response.send_modal(WarnModal(self, usuario, interaction.user))

    @app_commands.command(name="mute", description="Mutear a un usuario con panel")
    async def mute(self, interaction: discord.Interaction, usuario: discord.Member):
        if not await has_permission(interaction.user, "mute"):
            return await interaction.response.send_message("💀 No tienes permiso", ephemeral=True)

        await interaction.response.send_message(
            f"🔇 Configura el mute para {usuario.mention}",
            view=MuteView(self, usuario, interaction.user),
            ephemeral=True
        )

    @app_commands.command(name="ban", description="Banear a un usuario con panel")
    async def ban(self, interaction: discord.Interaction, usuario: discord.Member):
        if not await has_permission(interaction.user, "ban"):
            return await interaction.response.send_message("💀 No tienes permiso", ephemeral=True)

        await interaction.response.send_message(
            f"🔨 Configura el ban para {usuario.mention}",
            view=BanView(self, usuario, interaction.user),
            ephemeral=True
        )

    @app_commands.command(name="clear", description="Borrar mensajes con panel")
    async def clear(self, interaction: discord.Interaction):
        if not await has_permission(interaction.user, "clear"):
            return await interaction.response.send_message("💀 No tienes permiso", ephemeral=True)

        await interaction.response.send_message(
            "🧹 Configura el clear",
            view=ClearView(self, interaction.user),
            ephemeral=True
        )