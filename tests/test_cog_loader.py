from __future__ import annotations

import logging
from pathlib import Path

import pytest

from bot.cog_loader import (
    CogLoadError,
    discover_cogs,
    load_extensions,
    module_to_extension,
)


class FakeBot:
    def __init__(self, fail_extension: str | None = None) -> None:
        self.loaded_extensions: list[str] = []
        self.fail_extension = fail_extension

    def load_extension(self, extension: str) -> None:
        if extension == self.fail_extension:
            raise RuntimeError("simulated load failure")
        self.loaded_extensions.append(extension)


def test_discover_cogs_finds_python_modules(tmp_path: Path) -> None:
    cogs_dir = tmp_path / "cogs"
    cogs_dir.mkdir()
    (cogs_dir / "ping.py").write_text("", encoding="utf-8")
    (cogs_dir / "admin.py").write_text("", encoding="utf-8")
    (cogs_dir / "README.md").write_text("ignore", encoding="utf-8")

    discovered = discover_cogs(cogs_dir)

    assert discovered == ["admin", "ping"]


@pytest.mark.parametrize(
    ("module_name", "expected"),
    [
        ("ping", "bot.cogs.ping"),
        ("ping.py", "bot.cogs.ping"),
        ("nested/tools", "bot.cogs.nested.tools"),
        ("nested\\tools.py", "bot.cogs.nested.tools"),
    ],
)
def test_module_to_extension_conversion(module_name: str, expected: str) -> None:
    assert module_to_extension(module_name) == expected


def test_invalid_cog_logs_and_raises(caplog: pytest.LogCaptureFixture) -> None:
    bot = FakeBot(fail_extension="bot.cogs.broken")

    with caplog.at_level(logging.ERROR), pytest.raises(CogLoadError):
        load_extensions(bot=bot, module_names=["ping", "broken"])

    assert bot.loaded_extensions == ["bot.cogs.ping"]
    assert "Failed to load cog extension: bot.cogs.broken" in caplog.text
