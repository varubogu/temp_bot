# temp-bot

`discord.py` を使った、Cogベースで機能管理できるスラッシュコマンドBotです。

- English: [README.md](./README.md)
- 既存の日本語ドキュメント: [docs/ja/README.md](./docs/ja/README.md)

## 主な機能

- `discord.py` のスラッシュコマンド実装
- `src/bot/cogs/` からのCog自動検出
- 管理者向けコマンドによるCogの動的操作（`/cog-load`, `/cog-unload`, `/cog-reload`, `/cog-list`）
- 正規表現と確認UI付きのチャンネル名変更コマンド（`/rename-channel-created_at`）
- Pytest と Ruff によるテスト/品質チェック

## 必要環境

- Python 3.11+
- `uv`
- Discord Botトークン

## セットアップ

1. テンプレートから `.env` を作成します。

```bash
cp .env.example .env
```

2. `.env` にトークンを設定します。

```env
DISCORD_TOKEN=your_bot_token
```

3. 依存関係を同期します。

```bash
uv sync --all-groups
```

## 起動

```bash
uv run python -m bot.main
```

## テスト・品質チェック

```bash
uv run pytest
uv run ruff format .
uv run ruff check .
```

このリポジトリでは VS Code の以下設定を前提にしています。

```json
"python.analysis.typeCheckingMode": "strict"
```

## スラッシュコマンド

- `/ping`: WebSocketレイテンシを表示
- `/rename-channel-created_at`: カテゴリ名・チャンネル名の正規表現（`fullmatch`）に一致するチャンネル名へ作成日（`YYYYMMDD`）を付与
- `/cog-load <cog>`: Cogモジュールをロード
- `/cog-unload <cog>`: Cogモジュールをアンロード
- `/cog-reload <cog>`: Cogモジュールをリロード
- `/cog-list`: 検出済みCogとロード状態を表示

権限要件:

- Cog管理コマンドは管理者相当の権限が必要（`Administrator`、`Manage Guild`、または `admin` ロール名）
- `/rename-channel-created_at` は `Manage Channels` 権限が必要

## ディレクトリ構成

- `src/bot/main.py`: Botエントリポイントとコマンド同期
- `src/bot/cog_loader.py`: Cogの検出/ロード補助
- `src/bot/cogs/`: 各機能のCog
- `tests/`: Cog挙動とローダーのテスト
- `docs/ja/`: 日本語ドキュメント

## 補足

- Botトークンは `DISCORD_TOKEN`（またはフォールバックの `BOT_TOKEN`）から読み込みます。
- `.env.example` に `DISCORD_GUILD_ID` と `LOG_LEVEL` がありますが、現行コードでは `setup_hook` でグローバル同期を行います。
