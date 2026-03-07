# temp-bot

discord.py-based slash-command bot with cog-based feature management.

- Japanese: [README.ja.md](./README.ja.md)
- Existing Japanese docs: [docs/ja/README.md](./docs/ja/README.md)

## Features

- Slash commands powered by `discord.py`
- Cog auto-discovery from `src/bot/cogs/`
- Runtime cog operations via admin commands (`/cog-load`, `/cog-unload`, `/cog-reload`, `/cog-list`)
- Channel rename command with regex matching and confirmation UI (`/rename-channel-created_at`)
- Pytest-based tests and Ruff formatting/lint checks

## Requirements

- Python 3.11+
- `uv`
- Discord bot token

## Setup

1. Create `.env` from template.

```bash
cp .env.example .env
```

2. Set your token in `.env`.

```env
DISCORD_TOKEN=your_bot_token
```

3. Sync dependencies.

```bash
uv sync --all-groups
```

## Run

```bash
uv run python -m bot.main
```

## Test and Quality Checks

```bash
uv run pytest
uv run ruff format .
uv run ruff check .
```

VS Code setting used in this repository:

```json
"python.analysis.typeCheckingMode": "strict"
```

## Slash Commands

- `/ping`: shows websocket latency.
- `/rename-channel-created_at`: renames channels matching category/channel regex (`fullmatch`) by appending created date (`YYYYMMDD`).
- `/cog-load <cog>`: load a cog module.
- `/cog-unload <cog>`: unload a cog module.
- `/cog-reload <cog>`: reload a cog module.
- `/cog-list`: list discovered cogs and loaded state.

Permission notes:

- Cog admin commands require admin-equivalent user permissions (`Administrator`, `Manage Guild`, or role name `admin`).
- `/rename-channel-created_at` requires `Manage Channels`.

## Project Structure

- `src/bot/main.py`: bot entrypoint and global command sync
- `src/bot/cog_loader.py`: cog discovery/load helpers
- `src/bot/cogs/`: feature cogs
- `tests/`: unit tests for cog behavior and loading
- `docs/ja/`: Japanese setup/readme documents

## Notes

- Bot token is read from `DISCORD_TOKEN` (or fallback `BOT_TOKEN`).
- `.env.example` includes `DISCORD_GUILD_ID` and `LOG_LEVEL`; current code syncs commands globally in `setup_hook`.
