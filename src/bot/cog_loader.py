"""Cog discovery and loading helpers."""

from __future__ import annotations

import logging
import pkgutil
from pathlib import Path
from typing import Iterable

from discord.ext import commands

LOGGER = logging.getLogger(__name__)

COGS_PACKAGE = "bot.cogs"


class CogLoadError(RuntimeError):
    """Raised when a cog extension fails to load."""


class CogOperationError(RuntimeError):
    """Raised when a cog operation fails in a controlled way."""


def discover_cogs(cogs_dir: Path) -> list[str]:
    """Return sorted cog module names discovered under ``cogs_dir``."""
    discovered = [module.name for module in pkgutil.iter_modules([str(cogs_dir)])]
    return sorted(discovered)


def module_to_extension(module_name: str, package: str = COGS_PACKAGE) -> str:
    """Convert a module file/module name to a discord.py extension path."""
    normalized = module_name.strip()
    if normalized.endswith(".py"):
        normalized = normalized[:-3]
    normalized = normalized.replace("/", ".").replace("\\", ".")
    normalized = normalized.strip(".")
    return f"{package}.{normalized}"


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


def load_extensions(bot: object, module_names: Iterable[str]) -> dict[str, str]:
    """Load extensions and return per-module status messages."""
    results: dict[str, str] = {}
    for module_name in module_names:
        extension = module_to_extension(module_name) if "." not in module_name else module_name
        try:
            bot.load_extension(extension)
            LOGGER.info("Loaded extension %s", extension)
            results[extension] = "loaded"
        except commands.ExtensionAlreadyLoaded:
            LOGGER.info("Extension already loaded: %s", extension)
            results[extension] = "already_loaded"
        except commands.ExtensionNotFound as exc:
            LOGGER.warning("Extension not found %s: %s", extension, exc)
            results[extension] = f"not_found: {exc}"
        except commands.ExtensionFailed as exc:
            LOGGER.exception("Extension failed %s", extension)
            results[extension] = f"failed: {exc.original!r}"
        except Exception as exc:  # pragma: no cover - defensive
            LOGGER.exception("Failed to load cog extension: %s", extension)
            raise CogLoadError(f"Failed to load extension '{extension}'") from exc
    return results
