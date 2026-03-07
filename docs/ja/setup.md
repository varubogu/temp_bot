# セットアップ（`uv`）

このプロジェクトの依存関係インストール・実行・テストは `uv` を使います。

## 1. 依存関係を同期

```bash
uv sync
```

## 2. Bot を起動

```bash
uv run python -m bot.main
```

## 3. テストを実行

```bash
uv run pytest
```

## デプロイ前チェック

デプロイ前には、必ず最新コードで `uv run pytest` を実行し、テストがすべて成功することを確認してください。
