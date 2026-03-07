# セットアップガイド（日本語）

このドキュメントでは、`discord.py` ベースのスラッシュコマンド Bot をローカルでセットアップして実行する方法を説明します。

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

加えて、コミット/PR 前には次を実行してください。

```bash
uv run ruff format .
uv run ruff check .
```

また、VS Code の Pylance は `python.analysis.typeCheckingMode = "strict"` で運用し、Problems 上の型エラーも同じタイミングで解消してください。

## 4. Cog の有効化/無効化

機能は通常 `src/bot/cogs/` 配下の Cog モジュールとして管理します。Cog の有効化/無効化は、エントリポイント（例: `src/bot/main.py`）のロード処理で制御します。

- **有効化**: 対象 Cog を `load_extension(...)` の対象に追加する。
- **無効化**: 対象 Cog をロード対象から外す（または `unload_extension(...)` を使う）。

運用時は、必要な Cog のみをロードして起動時間と保守性を最適化してください。


## 5. 追加ドキュメント

詳細な `uv` ベースの開発手順は [setup.md](./setup.md) を参照してください。

## 6. チャンネル名リネームコマンド

`/rename-channel-created_at` は、カテゴリ名・チャンネル名を **正規表現** で指定し、一致したチャンネル名に作成日 (`YYYYMMDD`) を付与します。

- 引数1: `category_regex`（カテゴリ名に対する正規表現 / fullmatch）
- 引数2: `source_regex`（チャンネル名に対する正規表現 = 置換元パターン / fullmatch）
- 例: `category_regex=ticket-closed` / `source_regex=closed-[0-9]+`
- 実行時: 変更予定一覧を ephemeral で表示し、"はい/いいえ" で続行確認

チャンネル管理権限 (`Manage Channels`) が必要です。
