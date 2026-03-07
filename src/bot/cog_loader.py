"""Helpers for discovering and loading cog extensions."""

from __future__ import annotations

import logging
import pkgutil
from pathlib import Path

logger = logging.getLogger(__name__)


class CogLoadError(RuntimeError):
    """Raised when a cog extension could not be loaded."""


def discover_cogs(cogs_dir: Path) -> list[str]:
    """Discover cog module names from a target directory."""
    modules = [module.name for module in pkgutil.iter_modules([str(cogs_dir)])]
    return sorted(modules)


def module_to_extension(module_name: str, package: str = "bot.cogs") -> str:
    """Convert module name/path into a discord.py extension module path."""
    normalized = module_name.strip()
    if normalized.endswith(".py"):
        normalized = normalized[:-3]
    normalized = normalized.replace("/", ".").replace("\\", ".")
    normalized = normalized.strip(".")
    return f"{package}.{normalized}"


def load_extensions(bot: object, module_names: list[str], package: str = "bot.cogs") -> None:
    """Load each module name as an extension on the provided bot instance."""
    for module_name in module_names:
        extension = module_to_extension(module_name, package=package)
        try:
            bot.load_extension(extension)  # type: ignore[attr-defined]
        except Exception as exc:
            logger.exception("Failed to load cog extension: %s", extension)
            raise CogLoadError(f"Failed to load extension '{extension}'") from exc
