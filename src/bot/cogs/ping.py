from __future__ import annotations

from discord import Interaction, app_commands
from discord.ext import commands


class PingCog(commands.Cog):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

    @app_commands.command(name="ping", description="Show bot websocket latency.")
    async def ping(self, interaction: Interaction) -> None:
        latency_ms = round(self.bot.latency * 1000, 2)
        await interaction.response.send_message(f"🏓 Pong! Latency: {latency_ms}ms")


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(PingCog(bot))


async def teardown(bot: commands.Bot) -> None:
    cog = bot.get_cog("PingCog")
    if cog is not None:
        await bot.remove_cog(cog.__cog_name__)
