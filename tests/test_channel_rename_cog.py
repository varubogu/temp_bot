from __future__ import annotations

import ast
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

from bot.cogs.channel_rename import ChannelRenameCog


@dataclass
class FakeCategory:
    name: str


@dataclass
class FakeChannel:
    id: int
    name: str
    created_at: datetime
    category: FakeCategory | None


def test_build_renamed_channel_name_appends_created_date() -> None:
    created_at = datetime(2024, 5, 6, tzinfo=timezone.utc)

    renamed = ChannelRenameCog._build_renamed_channel_name("closed-1234", created_at)

    assert renamed == "closed-1234-20240506"


def test_build_renamed_channel_name_truncates_when_exceeding_limit() -> None:
    created_at = datetime(2024, 5, 6, tzinfo=timezone.utc)
    old_name = "a" * 100

    renamed = ChannelRenameCog._build_renamed_channel_name(old_name, created_at)

    assert len(renamed) == 100
    assert renamed.endswith("-20240506")


def test_collect_rename_plans_filters_by_regex() -> None:
    created_at = datetime(2024, 5, 6, tzinfo=timezone.utc)
    target_category = FakeCategory(name="ticket-closed")

    channels = [
        FakeChannel(
            id=1, name="closed-100", created_at=created_at, category=target_category
        ),
        FakeChannel(
            id=2, name="closed-abc", created_at=created_at, category=target_category
        ),
        FakeChannel(
            id=3,
            name="closed-300",
            created_at=created_at,
            category=FakeCategory(name="other"),
        ),
    ]

    plans = ChannelRenameCog._collect_rename_plans(
        channels,
        category_pattern=ChannelRenameCog._compile_regex(r"ticket-closed"),
        source_pattern=ChannelRenameCog._compile_regex(r"closed-[0-9]+"),
    )

    assert len(plans) == 1
    assert plans[0].channel_id == 1
    assert plans[0].old_name == "closed-100"
    assert plans[0].new_name == "closed-100-20240506"


def test_channel_rename_command_handler_does_not_use_reserved_prefixes() -> None:
    module_path = Path("src/bot/cogs/channel_rename.py")
    tree = ast.parse(module_path.read_text(encoding="utf-8"))

    cog_class = next(
        node
        for node in tree.body
        if isinstance(node, ast.ClassDef) and node.name == "ChannelRenameCog"
    )
    command_methods: list[str] = []

    for node in cog_class.body:
        if not isinstance(node, ast.AsyncFunctionDef):
            continue
        has_command_decorator = any(
            isinstance(decorator, ast.Call)
            and isinstance(decorator.func, ast.Attribute)
            and isinstance(decorator.func.value, ast.Name)
            and decorator.func.value.id == "app_commands"
            and decorator.func.attr == "command"
            for decorator in node.decorator_list
        )
        if has_command_decorator:
            command_methods.append(node.name)

    assert command_methods
    assert all(
        not method_name.startswith(("cog_", "bot_")) for method_name in command_methods
    )


def test_collect_rename_plans_uses_fullmatch_for_category_regex() -> None:
    created_at = datetime(2024, 5, 6, tzinfo=timezone.utc)
    channels = [
        FakeChannel(
            id=10,
            name="closed-100",
            created_at=created_at,
            category=FakeCategory(name="ticket-closed"),
        )
    ]

    plans = ChannelRenameCog._collect_rename_plans(
        channels,
        category_pattern=ChannelRenameCog._compile_regex(r"ticket"),
        source_pattern=ChannelRenameCog._compile_regex(r"closed-[0-9]+"),
    )

    assert plans == []
