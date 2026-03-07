# セットアップガイド（日本語）

このドキュメントでは、`discord.py` ベースのスラッシュコマンド Bot をローカルでセットアップして実行する方法を説明します。

詳細な `uv` ベースの手順は [`setup.md`](./setup.md) を参照してください。

## 1. 事前準備

1. Python と `uv` をインストールします。
2. リポジトリのルートに `.env` ファイルを作成します（`.env.example` をコピーして編集）。

```bash
cp .env.example .env
```

`.env` には最低限以下を設定してください。

- `DISCORD_TOKEN`: Discord Bot トークン
- `DISCORD_GUILD_ID`: （任意）ギルド単位でコマンド同期したい場合に指定
- `LOG_LEVEL`: ログレベル（例: `INFO`）

## 2. 実行方法

Bot は次のコマンドで起動できます。

```bash
uv run python -m bot.main
```

## 3. テスト

テストは以下で実行します。

```bash
uv run pytest
```

## 4. デプロイ前の確認

デプロイ前に `uv run pytest` を実行し、失敗がない状態でリリースしてください。

## 5. Cog の有効化/無効化

機能は通常 `src/bot/cogs/` 配下の Cog モジュールとして管理します。Cog の有効化/無効化は、エントリポイント（例: `src/bot/main.py`）のロード処理で制御します。

- **有効化**: 対象 Cog を `load_extension(...)` の対象に追加する。
- **無効化**: 対象 Cog をロード対象から外す（または `unload_extension(...)` を使う）。

運用時は、必要な Cog のみをロードして起動時間と保守性を最適化してください。
