# 開発環境セットアップ（uv）

このプロジェクトは `uv` を利用して依存関係と実行環境を管理します。

## 1. 依存関係の同期

```bash
uv sync --all-groups
```

## 2. Bot の起動

```bash
uv run python -m bot.main
```

## 3. テスト実行

```bash
uv run pytest
```

## 4. 開発時の品質チェック（必須）

コミット/PR 前には、次の 3 つを同じタイミングで実施してください。

```bash
uv run ruff format .
uv run ruff check .
```

- VS Code の Pylance は `python.analysis.typeCheckingMode = "strict"` に設定し、Problems に出る型エラーも Ruff と同じタイミングで解消してください。

## 5. Cog のON/OFF運用

- `src/bot/cogs/` にある Cog をモジュールとして読み込みます。
- ランタイムでは管理者向けのスラッシュコマンド（`/cog-load`, `/cog-unload`, `/cog-reload`, `/cog-list`）で切り替え可能です。
- デプロイ前には不要な Cog を無効化し、`uv run pytest` で最低限の動作確認を行ってください。
