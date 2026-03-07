# セットアップ（uv）

このプロジェクトでは、依存関係の同期・実行・テストを `uv` で統一します。

## 依存関係を同期

```bash
uv sync
```

## Bot を起動

```bash
uv run python -m bot.main
```

## テストを実行

```bash
uv run pytest
```

## デプロイ前チェック

デプロイ前には必ず `uv run pytest` を実行し、すべてのテストが成功していることを確認してください。
