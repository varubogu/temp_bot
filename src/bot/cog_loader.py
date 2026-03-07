from __future__ import annotations

import logging
from pathlib import Path
from typing import Iterable, Protocol

from discord.ext import commands

LOGGER = logging.getLogger(__name__)

COGS_PACKAGE = "bot.cogs"


class CogOperationError(RuntimeError):
    """Raised when a cog operation fails in a controlled way."""


class LoadExtensionCapable(Protocol):
    async def load_extension(
        self, name: str, *, package: str | None = None
    ) -> None: ...


class UnloadExtensionCapable(Protocol):
    async def unload_extension(
        self, name: str, *, package: str | None = None
    ) -> None: ...


class ReloadExtensionCapable(Protocol):
    async def reload_extension(
        self, name: str, *, package: str | None = None
    ) -> None: ...


def discover_cog_modules(cogs_dir: Path | None = None) -> list[str]:
    """Discover importable cog modules from `src/bot/cogs/*.py`."""
    if cogs_dir is None:
        cogs_dir = Path(__file__).resolve().parent / "cogs"

    modules: list[str] = []
    for file_path in sorted(cogs_dir.glob("*.py")):
        if file_path.name.startswith("_") or file_path.stem == "__init__":
            continue
        modules.append(f"{COGS_PACKAGE}.{file_path.stem}")
    return modules


async def load_extensions(
    bot: LoadExtensionCapable, modules: Iterable[str]
) -> dict[str, str]:
    """Load extensions and return per-module status messages."""
    results: dict[str, str] = {}
    for module in modules:
        try:
            await bot.load_extension(module)
            LOGGER.info("Loaded extension %s", module)
            results[module] = "loaded"
        except commands.ExtensionAlreadyLoaded:
            LOGGER.info("Extension already loaded: %s", module)
            results[module] = "already_loaded"
        except commands.ExtensionNotFound as exc:
            LOGGER.warning("Extension not found %s: %s", module, exc)
            results[module] = f"not_found: {exc}"
        except commands.ExtensionFailed as exc:
            LOGGER.exception("Extension failed %s", module)
            results[module] = f"failed: {exc.original!r}"
        except Exception as exc:  # pragma: no cover - defensive
            LOGGER.exception("Unexpected extension load error: %s", module)
            results[module] = f"error: {exc!r}"
    return results


async def load_extension_safe(bot: LoadExtensionCapable, module: str) -> str:
    try:
        await bot.load_extension(module)
        LOGGER.info("Loaded extension %s", module)
        return "loaded"
    except commands.ExtensionAlreadyLoaded:
        return "already_loaded"
    except commands.ExtensionNotFound as exc:
        raise CogOperationError(f"Extension not found: {module}") from exc
    except commands.ExtensionFailed as exc:
        raise CogOperationError(f"Failed to load {module}: {exc.original!r}") from exc


async def unload_extension_safe(bot: UnloadExtensionCapable, module: str) -> str:
    try:
        await bot.unload_extension(module)
        LOGGER.info("Unloaded extension %s", module)
        return "unloaded"
    except commands.ExtensionNotLoaded as exc:
        raise CogOperationError(f"Extension is not loaded: {module}") from exc
    except commands.ExtensionNotFound as exc:
        raise CogOperationError(f"Extension not found: {module}") from exc


async def reload_extension_safe(bot: ReloadExtensionCapable, module: str) -> str:
    try:
        await bot.reload_extension(module)
        LOGGER.info("Reloaded extension %s", module)
        return "reloaded"
    except commands.ExtensionNotLoaded as exc:
        raise CogOperationError(f"Extension is not loaded: {module}") from exc
    except commands.ExtensionNotFound as exc:
        raise CogOperationError(f"Extension not found: {module}") from exc
    except commands.ExtensionFailed as exc:
        raise CogOperationError(f"Failed to reload {module}: {exc.original!r}") from exc
