from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import datetime
from re import Pattern
from typing import Any, Protocol, Sequence, cast

import discord
from discord import Interaction, app_commands
from discord.ext import commands

MAX_CHANNEL_NAME_LENGTH = 100


@dataclass(frozen=True)
class RenamePlan:
    channel_id: int
    old_name: str
    new_name: str


class CategoryLike(Protocol):
    @property
    def name(self) -> str: ...


class ChannelForPlan(Protocol):
    @property
    def id(self) -> int: ...

    @property
    def name(self) -> str: ...

    @property
    def created_at(self) -> datetime: ...

    @property
    def category(self) -> CategoryLike | None: ...


class EditableChannel(ChannelForPlan, Protocol):
    async def edit(self, *, name: str, reason: str | None = None) -> Any: ...


class RenameConfirmView(discord.ui.View):
    def __init__(self, author_id: int, timeout: float = 60.0) -> None:
        super().__init__(timeout=timeout)
        self.author_id = author_id
        self.confirmed: bool | None = None

    async def interaction_check(self, interaction: Interaction) -> bool:
        if interaction.user.id != self.author_id:
            await interaction.response.send_message(
                "この確認操作はコマンド実行者のみ操作できます。", ephemeral=True
            )
            return False
        return True

    @discord.ui.button(label="はい", style=discord.ButtonStyle.success)
    async def confirm(
        self, interaction: Interaction, button: discord.ui.Button[discord.ui.View]
    ) -> None:
        del button
        self.confirmed = True
        self.stop()
        await interaction.response.defer()

    @discord.ui.button(label="いいえ", style=discord.ButtonStyle.secondary)
    async def cancel(
        self, interaction: Interaction, button: discord.ui.Button[discord.ui.View]
    ) -> None:
        del button
        self.confirmed = False
        self.stop()
        await interaction.response.defer()


class ChannelRenameCog(commands.Cog):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

    @staticmethod
    def format_created_date(created_at: datetime) -> str:
        return created_at.strftime("%Y%m%d")

    @staticmethod
    def compile_regex(pattern: str) -> Pattern[str]:
        return re.compile(pattern)

    @classmethod
    def build_renamed_channel_name(cls, old_name: str, created_at: datetime) -> str:
        date_str = cls.format_created_date(created_at)
        suffix = f"-{date_str}"
        max_name_len = MAX_CHANNEL_NAME_LENGTH - len(suffix)
        return f"{old_name[:max_name_len]}{suffix}"

    @classmethod
    def collect_rename_plans(
        cls,
        channels: Sequence[ChannelForPlan],
        category_pattern: Pattern[str],
        source_pattern: Pattern[str],
    ) -> list[RenamePlan]:
        plans: list[RenamePlan] = []
        for channel in channels:
            category = channel.category
            if category is None or not category_pattern.fullmatch(category.name):
                continue

            old_name = channel.name
            if not source_pattern.fullmatch(old_name):
                continue

            new_name = cls.build_renamed_channel_name(old_name, channel.created_at)
            if new_name == old_name:
                continue

            plans.append(
                RenamePlan(channel_id=channel.id, old_name=old_name, new_name=new_name)
            )

        return plans

    @staticmethod
    def format_preview_message(
        category_regex: str, source_regex: str, plans: list[RenamePlan]
    ) -> str:
        lines = [
            "以下の条件に一致したチャンネル名を変更します:",
            f"- カテゴリ正規表現: `{category_regex}`",
            f"- チャンネル名正規表現(置換元): `{source_regex}`",
            "",
        ]
        for plan in plans:
            lines.append(f"• `{plan.old_name}` → `{plan.new_name}`")

        lines.extend(["", "このまま続行しますか？"])
        return "\n".join(lines)

    @app_commands.command(
        name="rename-channel-created_at",
        description="カテゴリ/チャンネル名の正規表現に一致するチャンネル名へ作成日を付与します。",
    )
    @app_commands.describe(
        category_regex="カテゴリ名に対する正規表現（fullmatch）",
        source_regex="チャンネル名に対する正規表現（fullmatch）",
    )
    @app_commands.checks.has_permissions(manage_channels=True)
    async def rename_closed_channels(
        self,
        interaction: Interaction,
        category_regex: str,
        source_regex: str,
    ) -> None:
        if interaction.guild is None:
            await interaction.response.send_message(
                "このコマンドはサーバー内でのみ利用できます。", ephemeral=True
            )
            return

        try:
            category_pattern = self.compile_regex(category_regex)
            source_pattern = self.compile_regex(source_regex)
        except re.error as exc:
            await interaction.response.send_message(
                f"正規表現が不正です: {exc}", ephemeral=True
            )
            return

        plans = self.collect_rename_plans(
            interaction.guild.channels,
            category_pattern=category_pattern,
            source_pattern=source_pattern,
        )
        if not plans:
            await interaction.response.send_message(
                "条件に一致する変更対象チャンネルが見つかりませんでした。",
                ephemeral=True,
            )
            return

        view = RenameConfirmView(author_id=interaction.user.id)
        await interaction.response.send_message(
            self.format_preview_message(category_regex, source_regex, plans),
            ephemeral=True,
            view=view,
        )

        await view.wait()

        if view.confirmed is not True:
            await interaction.edit_original_response(
                content="処理をキャンセルしました。", view=None
            )
            return

        renamed_count = 0
        failed_lines: list[str] = []

        channels_by_id: dict[int, EditableChannel] = {}
        for channel in interaction.guild.channels:
            if hasattr(channel, "edit"):
                channels_by_id[channel.id] = cast(EditableChannel, channel)

        for plan in plans:
            channel = channels_by_id.get(plan.channel_id)
            if channel is None:
                failed_lines.append(f"• `{plan.old_name}`: チャンネルが見つかりません")
                continue
            try:
                await channel.edit(
                    name=plan.new_name, reason="rename-channel-created_at command"
                )
                renamed_count += 1
            except discord.HTTPException as exc:
                failed_lines.append(f"• `{plan.old_name}`: 変更失敗 ({exc})")

        result_lines = [f"{renamed_count} 件のチャンネル名を変更しました。"]
        if failed_lines:
            result_lines.append("\n失敗一覧:")
            result_lines.extend(failed_lines)

        await interaction.edit_original_response(
            content="\n".join(result_lines), view=None
        )


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(ChannelRenameCog(bot))


async def teardown(bot: commands.Bot) -> None:
    cog = bot.get_cog("ChannelRenameCog")
    if cog is not None:
        await bot.remove_cog(cog.__cog_name__)
