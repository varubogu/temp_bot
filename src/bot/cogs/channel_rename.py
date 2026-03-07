from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import datetime

import discord
from discord import Interaction, app_commands
from discord.ext import commands

CLOSED_CHANNEL_PATTERN = re.compile(r"^closed-(?P<base>.+?)(?:-\d{8})?$")
MAX_CHANNEL_NAME_LENGTH = 100


@dataclass(frozen=True)
class RenamePlan:
    channel_id: int
    old_name: str
    new_name: str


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
        self.confirmed = True
        self.stop()
        await interaction.response.defer()

    @discord.ui.button(label="いいえ", style=discord.ButtonStyle.secondary)
    async def cancel(
        self, interaction: Interaction, button: discord.ui.Button[discord.ui.View]
    ) -> None:
        self.confirmed = False
        self.stop()
        await interaction.response.defer()


class ChannelRenameCog(commands.Cog):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

    @staticmethod
    def _format_created_date(created_at: datetime) -> str:
        return created_at.strftime("%Y%m%d")

    @classmethod
    def _build_renamed_channel_name(cls, old_name: str, created_at: datetime) -> str | None:
        match = CLOSED_CHANNEL_PATTERN.match(old_name)
        if not match:
            return None

        base = match.group("base")
        date_str = cls._format_created_date(created_at)
        suffix = f"-{date_str}"
        max_base_len = MAX_CHANNEL_NAME_LENGTH - len("closed-") - len(suffix)
        truncated_base = base[:max_base_len]
        return f"closed-{truncated_base}{suffix}"

    @classmethod
    def _collect_rename_plans(
        cls, channels: list[discord.abc.GuildChannel], category_name: str
    ) -> list[RenamePlan]:
        plans: list[RenamePlan] = []
        for channel in channels:
            category = getattr(channel, "category", None)
            if category is None or category.name != category_name:
                continue

            old_name = getattr(channel, "name", "")
            created_at = getattr(channel, "created_at", None)
            channel_id = getattr(channel, "id", None)
            if created_at is None or channel_id is None:
                continue

            new_name = cls._build_renamed_channel_name(old_name, created_at)
            if new_name is None or new_name == old_name:
                continue

            plans.append(RenamePlan(channel_id=channel_id, old_name=old_name, new_name=new_name))

        return plans

    @staticmethod
    def _format_preview_message(category_name: str, plans: list[RenamePlan]) -> str:
        lines = [
            f"カテゴリ `{category_name}` の対象チャンネルを以下のように変更します:",
            "",
        ]
        for plan in plans:
            lines.append(f"• `{plan.old_name}` → `{plan.new_name}`")

        lines.extend(["", "このまま続行しますか？"])
        return "\n".join(lines)

    @app_commands.command(
        name="rename-closed-channels",
        description="指定カテゴリ内の closed-* チャンネル名に作成日を付与します。",
    )
    @app_commands.checks.has_permissions(manage_channels=True)
    async def rename_closed_channels(
        self, interaction: Interaction, category_name: str
    ) -> None:
        if interaction.guild is None:
            await interaction.response.send_message(
                "このコマンドはサーバー内でのみ利用できます。", ephemeral=True
            )
            return

        plans = self._collect_rename_plans(interaction.guild.channels, category_name)
        if not plans:
            await interaction.response.send_message(
                "条件に一致する変更対象チャンネルが見つかりませんでした。", ephemeral=True
            )
            return

        view = RenameConfirmView(author_id=interaction.user.id)
        await interaction.response.send_message(
            self._format_preview_message(category_name, plans),
            ephemeral=True,
            view=view,
        )

        await view.wait()

        if view.confirmed is not True:
            await interaction.edit_original_response(content="処理をキャンセルしました。", view=None)
            return

        renamed_count = 0
        failed_lines: list[str] = []

        channels_by_id: dict[int, discord.abc.GuildChannel] = {
            channel.id: channel for channel in interaction.guild.channels if hasattr(channel, "id")
        }

        for plan in plans:
            channel = channels_by_id.get(plan.channel_id)
            if channel is None:
                failed_lines.append(f"• `{plan.old_name}`: チャンネルが見つかりません")
                continue
            try:
                await channel.edit(name=plan.new_name, reason="rename-closed-channels command")
                renamed_count += 1
            except discord.HTTPException as exc:
                failed_lines.append(f"• `{plan.old_name}`: 変更失敗 ({exc})")

        result_lines = [f"{renamed_count} 件のチャンネル名を変更しました。"]
        if failed_lines:
            result_lines.append("\n失敗一覧:")
            result_lines.extend(failed_lines)

        await interaction.edit_original_response(content="\n".join(result_lines), view=None)


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(ChannelRenameCog(bot))


async def teardown(bot: commands.Bot) -> None:
    cog = bot.get_cog("ChannelRenameCog")
    if cog is not None:
        await bot.remove_cog(cog.__cog_name__)
