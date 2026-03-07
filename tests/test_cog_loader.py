from __future__ import annotations

import logging
from pathlib import Path

import pytest

from bot.cog_loader import CogLoadError, discover_cogs, load_extensions, module_to_extension


class FakeBot:
    def __init__(self, fail_extension: str | None = None) -> None:
        self.fail_extension = fail_extension
        self.loaded_extensions: list[str] = []

    def load_extension(self, extension: str) -> None:
        if extension == self.fail_extension:
            raise RuntimeError("simulated failure")
        self.loaded_extensions.append(extension)


def test_discover_cogs_finds_modules(tmp_path: Path) -> None:
    cogs_dir = tmp_path / "cogs"
    cogs_dir.mkdir()
    (cogs_dir / "alpha.py").write_text("", encoding="utf-8")
    (cogs_dir / "beta.py").write_text("", encoding="utf-8")
    (cogs_dir / "notes.txt").write_text("ignored", encoding="utf-8")

    assert discover_cogs(cogs_dir) == ["alpha", "beta"]


@pytest.mark.parametrize(
    ("module_name", "expected"),
    [
        ("ping", "bot.cogs.ping"),
        ("ping.py", "bot.cogs.ping"),
        ("admin/tools", "bot.cogs.admin.tools"),
        ("admin\\tools.py", "bot.cogs.admin.tools"),
    ],
)
def test_module_to_extension_conversion(module_name: str, expected: str) -> None:
    assert module_to_extension(module_name) == expected


def test_invalid_cog_logs_and_raises(caplog: pytest.LogCaptureFixture) -> None:
    fake_bot = FakeBot(fail_extension="bot.cogs.broken")

    with caplog.at_level(logging.ERROR), pytest.raises(CogLoadError):
        load_extensions(fake_bot, ["ping", "broken"])

    assert fake_bot.loaded_extensions == ["bot.cogs.ping"]
    assert "Failed to load cog extension: bot.cogs.broken" in caplog.text
