from __future__ import annotations

import discord
from discord import Interaction, app_commands
from discord.ext import commands

from bot.cog_loader import (
    COGS_PACKAGE,
    CogOperationError,
    discover_cog_modules,
    load_extension_safe,
    reload_extension_safe,
    unload_extension_safe,
)


class AdminCog(commands.Cog):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

    async def cog_app_command_error(
        self, interaction: Interaction, error: app_commands.AppCommandError
    ) -> None:
        message = str(error)
        if isinstance(error, app_commands.CheckFailure):
            message = "Admin permissions are required to run this command."

        if interaction.response.is_done():
            await interaction.followup.send(message, ephemeral=True)
        else:
            await interaction.response.send_message(message, ephemeral=True)

    @staticmethod
    def _normalize_module(cog: str) -> str:
        cog = cog.strip()
        if cog.startswith(f"{COGS_PACKAGE}."):
            return cog
        return f"{COGS_PACKAGE}.{cog}"

    @staticmethod
    async def _is_admin(interaction: Interaction) -> bool:
        user = interaction.user
        if not isinstance(user, discord.Member):
            return False

        if user.guild_permissions.administrator:
            return True
        if user.guild_permissions.manage_guild:
            return True

        roles = user.roles
        return any(role.name.lower() == "admin" for role in roles)

    admin_check = app_commands.check(_is_admin)

    @app_commands.command(name="cog-load", description="Load a cog extension.")
    @admin_check
    async def load_cog_command(self, interaction: Interaction, cog: str) -> None:
        module = self._normalize_module(cog)
        try:
            status = await load_extension_safe(self.bot, module)
            await interaction.response.send_message(
                f"✅ {module}: {status}", ephemeral=True
            )
        except CogOperationError as exc:
            await interaction.response.send_message(f"❌ {exc}", ephemeral=True)

    @app_commands.command(name="cog-unload", description="Unload a cog extension.")
    @admin_check
    async def unload_cog_command(self, interaction: Interaction, cog: str) -> None:
        module = self._normalize_module(cog)
        try:
            status = await unload_extension_safe(self.bot, module)
            await interaction.response.send_message(
                f"✅ {module}: {status}", ephemeral=True
            )
        except CogOperationError as exc:
            await interaction.response.send_message(f"❌ {exc}", ephemeral=True)

    @app_commands.command(name="cog-reload", description="Reload a cog extension.")
    @admin_check
    async def reload_cog_command(self, interaction: Interaction, cog: str) -> None:
        module = self._normalize_module(cog)
        try:
            status = await reload_extension_safe(self.bot, module)
            await interaction.response.send_message(
                f"✅ {module}: {status}", ephemeral=True
            )
        except CogOperationError as exc:
            await interaction.response.send_message(f"❌ {exc}", ephemeral=True)

    @app_commands.command(
        name="cog-list", description="List available and loaded cogs."
    )
    @admin_check
    async def list_cogs_command(self, interaction: Interaction) -> None:
        discovered = discover_cog_modules()
        loaded = set(self.bot.extensions.keys())

        lines: list[str] = []
        for module in discovered:
            state = "ON" if module in loaded else "OFF"
            lines.append(f"• {module} [{state}]")

        if not lines:
            lines.append("No cogs found in bot.cogs.")

        await interaction.response.send_message("\n".join(lines), ephemeral=True)


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(AdminCog(bot))


async def teardown(bot: commands.Bot) -> None:
    cog = bot.get_cog("AdminCog")
    if cog is not None:
        await bot.remove_cog(cog.__cog_name__)
