from __future__ import annotations

import logging
import os

import discord
from discord import app_commands
from discord.ext import commands

from bot.cog_loader import discover_cog_modules, load_extensions


logging.basicConfig(level=logging.INFO)
LOGGER = logging.getLogger(__name__)


class TempBot(commands.Bot):
    async def setup_hook(self) -> None:
        modules = discover_cog_modules()
        results = await load_extensions(self, modules)
        LOGGER.info("Extension bootstrap results: %s", results)

        synced = await self.tree.sync()
        LOGGER.info("Synced %s application commands", len(synced))


intents = discord.Intents.default()
intents.guilds = True

bot = TempBot(command_prefix="!", intents=intents)


@bot.event
async def on_ready() -> None:
    if bot.user:
        LOGGER.info("Logged in as %s (%s)", bot.user, bot.user.id)


@bot.tree.error
async def on_app_command_error(
    interaction: discord.Interaction, error: app_commands.AppCommandError
) -> None:
    LOGGER.exception("App command error for %s", interaction.command, exc_info=error)

    if isinstance(error, app_commands.CheckFailure):
        message = "You do not have permission to use this command."
    elif isinstance(error, app_commands.CommandOnCooldown):
        message = f"This command is on cooldown. Try again in {error.retry_after:.1f}s."
    else:
        message = f"Command failed: {error}"

    if interaction.response.is_done():
        await interaction.followup.send(message, ephemeral=True)
    else:
        await interaction.response.send_message(message, ephemeral=True)


def main() -> None:
    token = os.getenv("DISCORD_TOKEN") or os.getenv("BOT_TOKEN")
    if not token:
        raise RuntimeError("Missing bot token. Set DISCORD_TOKEN or BOT_TOKEN.")

    bot.run(token)


if __name__ == "__main__":
    main()
