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
- Run formatting with `uv run ruff format .`.
- Run lint checks with `uv run ruff check .`.
- In VS Code, enable Pylance strict mode (`python.analysis.typeCheckingMode = "strict"`) and resolve its diagnostics at the same timing as Ruff checks (for example, before each commit/PR).
- Use `uv run` for Python tooling to keep environments consistent.
