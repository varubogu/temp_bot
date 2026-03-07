# AGENTS.md

## Scope
These instructions apply to the entire repository tree.

## Project purpose
This project is a **discord.py slash-command bot**. Keep contributions focused on clear command behavior, maintainability, and ease of local development.

## Coding conventions
- Use Python type hints for public functions, methods, and complex local variables where helpful.
- Use the standard `logging` module instead of `print` statements for runtime output.
- Organize bot features using cogs under `src/bot/cogs/`.
- Keep modules small and focused, and avoid monolithic command files.

## Run and test commands
- Run the bot with `uv run python -m bot.main` (or equivalent project entrypoint).
- Run tests with `uv run pytest`.
- Use `uv run` for Python tooling to keep environments consistent.
