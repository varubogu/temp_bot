from __future__ import annotations

from pathlib import Path

import pytest
from discord.ext import commands

from bot import cog_loader


class FakeBot:
    def __init__(self) -> None:
        self.loaded: set[str] = set()

    async def load_extension(
        self, name: str, *, package: str | None = None
    ) -> None:
        del package
        if name == "bot.cogs.missing":
            raise commands.ExtensionNotFound(name)
        if name == "bot.cogs.broken":
            raise commands.ExtensionFailed(name, RuntimeError("boom"))
        if name in self.loaded:
            raise commands.ExtensionAlreadyLoaded(name)
        self.loaded.add(name)


@pytest.fixture
def cogs_dir(tmp_path: Path) -> Path:
    (tmp_path / "__init__.py").write_text("", encoding="utf-8")
    (tmp_path / "ping.py").write_text("", encoding="utf-8")
    (tmp_path / "admin.py").write_text("", encoding="utf-8")
    (tmp_path / "_private.py").write_text("", encoding="utf-8")
    return tmp_path


def test_discover_cog_modules_returns_sorted_modules(cogs_dir: Path) -> None:
    modules = cog_loader.discover_cog_modules(cogs_dir)

    assert modules == ["bot.cogs.admin", "bot.cogs.ping"]


@pytest.mark.asyncio
async def test_load_extensions_collects_statuses() -> None:
    bot = FakeBot()

    result = await cog_loader.load_extensions(
        bot, ["bot.cogs.ping", "bot.cogs.ping", "bot.cogs.missing", "bot.cogs.broken"]
    )

    assert result["bot.cogs.ping"] == "already_loaded"
    assert result["bot.cogs.missing"].startswith("not_found:")
    assert result["bot.cogs.broken"].startswith("failed:")


@pytest.mark.asyncio
async def test_load_extension_safe_raises_cog_operation_error() -> None:
    bot = FakeBot()

    with pytest.raises(cog_loader.CogOperationError, match="Extension not found"):
        await cog_loader.load_extension_safe(bot, "bot.cogs.missing")
