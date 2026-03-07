"""Cog discovery and loading helpers."""

from __future__ import annotations

import logging
import pkgutil
from pathlib import Path

logger = logging.getLogger(__name__)


class CogLoadError(RuntimeError):
    """Raised when a cog extension fails to load."""


def discover_cogs(cogs_dir: Path) -> list[str]:
    """Return sorted cog module names discovered under ``cogs_dir``."""
    discovered = [module.name for module in pkgutil.iter_modules([str(cogs_dir)])]
    return sorted(discovered)


def module_to_extension(module_name: str, package: str = "bot.cogs") -> str:
    """Convert a module file/module name to a discord.py extension path."""
    normalized = module_name.strip()
    if normalized.endswith(".py"):
        normalized = normalized[:-3]
    normalized = normalized.replace("/", ".").replace("\\", ".")
    normalized = normalized.strip(".")
    return f"{package}.{normalized}"


def load_extensions(bot: object, module_names: list[str], package: str = "bot.cogs") -> None:
    """Load discovered module names as extensions using ``bot.load_extension``."""
    for module_name in module_names:
        extension = module_to_extension(module_name=module_name, package=package)
        try:
            bot.load_extension(extension)  # type: ignore[attr-defined]
        except Exception as exc:  # pragma: no cover - exercised via tests
            logger.exception("Failed to load cog extension: %s", extension)
            raise CogLoadError(f"Failed to load extension '{extension}'") from exc
