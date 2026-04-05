import discord
from discord.ext import commands
from discord import app_commands
from utils.permissions import (
    has_permission,
    ALL_PERMISSIONS,
    grant_user_permission,
    revoke_user_permission,
    grant_role_permission,
    revoke_role_permission
)


def emb(title, desc):
    return discord.Embed(title=f"😈 {title}", description=desc, color=discord.Color.red())


class PermissionSelect(discord.ui.Select):
    def __init__(self):
        options = [discord.SelectOption(label=p, value=p) for p in sorted(ALL_PERMISSIONS)]
        super().__init__(
            placeholder="Selecciona el permiso",
            min_values=1,
            max_values=1,
            options=options
        )

    async def callback(self, interaction: discord.Interaction):
        self.view.selected_permission = self.values[0]
        await interaction.response.send_message(
            f"✅ Permiso seleccionado: `{self.values[0]}`",
            ephemeral=True
        )


class RoleTargetSelect(discord.ui.RoleSelect):
    def __init__(self):
        super().__init__(placeholder="Selecciona un rol")

    async def callback(self, interaction: discord.Interaction):
        self.view.selected_role = self.values[0]
        self.view.selected_user = None
        await interaction.response.send_message(
            f"✅ Rol seleccionado: {self.values[0].mention}",
            ephemeral=True
        )


class UserTargetSelect(discord.ui.UserSelect):
    def __init__(self):
        super().__init__(placeholder="Selecciona un usuario")

    async def callback(self, interaction: discord.Interaction):
        self.view.selected_user = self.values[0]
        self.view.selected_role = None
        await interaction.response.send_message(
            f"✅ Usuario seleccionado: {self.values[0].mention}",
            ephemeral=True
        )


class PermissionPanelView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=180)
        self.selected_permission = None
        self.selected_role = None
        self.selected_user = None

        self.add_item(PermissionSelect())
        self.add_item(RoleTargetSelect())
        self.add_item(UserTargetSelect())

    @discord.ui.button(label="Permitir", style=discord.ButtonStyle.success)
    async def permitir(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not self.selected_permission:
            return await interaction.response.send_message("Falta seleccionar permiso.", ephemeral=True)

        if self.selected_user:
            await grant_user_permission(interaction.guild.id, self.selected_user.id, self.selected_permission)
            return await interaction.response.send_message(
                embed=emb("Permiso otorgado", f"Se permitió `{self.selected_permission}` a {self.selected_user.mention}"),
                ephemeral=True
            )

        if self.selected_role:
            await grant_role_permission(interaction.guild.id, self.selected_role.id, self.selected_permission)
            return await interaction.response.send_message(
                embed=emb("Permiso otorgado", f"Se permitió `{self.selected_permission}` al rol {self.selected_role.mention}"),
                ephemeral=True
            )

        await interaction.response.send_message("Selecciona un rol o un usuario.", ephemeral=True)

    @discord.ui.button(label="Revocar", style=discord.ButtonStyle.danger)
    async def revocar(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not self.selected_permission:
            return await interaction.response.send_message("Falta seleccionar permiso.", ephemeral=True)

        if self.selected_user:
            await revoke_user_permission(interaction.guild.id, self.selected_user.id, self.selected_permission)
            return await interaction.response.send_message(
                embed=emb("Permiso revocado", f"Se revocó `{self.selected_permission}` a {self.selected_user.mention}"),
                ephemeral=True
            )

        if self.selected_role:
            await revoke_role_permission(interaction.guild.id, self.selected_role.id, self.selected_permission)
            return await interaction.response.send_message(
                embed=emb("Permiso revocado", f"Se revocó `{self.selected_permission}` al rol {self.selected_role.mention}"),
                ephemeral=True
            )

        await interaction.response.send_message("Selecciona un rol o un usuario.", ephemeral=True)


class PermissionPanel(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="perm_panel", description="Panel para dar o quitar permisos por rol o usuario")
    async def perm_panel(self, interaction: discord.Interaction):
        if not await has_permission(interaction.user, "config"):
            return await interaction.response.send_message("💀 Sin permiso", ephemeral=True)

        await interaction.response.send_message(
            "⚙️ Panel de permisos: elige permiso y destino",
            view=PermissionPanelView(),
            ephemeral=True
        )